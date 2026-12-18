#!/usr/bin/env python3
"""English guard: the repo speaks English, all the way down to the bytes.

Fails (exit 1) when it finds, in any tracked file or any untracked file that git does not ignore:

* Cyrillic characters in a file or directory name;
* Cyrillic characters in text (UTF-8), including escaped forms that hide them from a plain grep:
  JSON/Python ``\\u`` escapes, XML/HTML character references, STEP ``\\X2\\`` strings, DXF ``\\U+`` codes,
  percent-encoded and ``\\x``-escaped UTF-8;
* text in a legacy 8-bit Cyrillic code page (cp1251);
* Cyrillic inside binaries we generate: every member of zip-based CAD files (.FCStd, .3mf, ...), the
  header of binary STL files, PNG text chunks, the JSON chunk of .glb models, and embedded UTF-8 strings
  in any other binary;
* a retired project name (stored only as salted SHA-256 hashes in ``legacy-names.sha256``, so this
  script never has to spell them out), matched as a whole word, case-insensitively.

Every finding prints as ``path[!zip-member]:line:col: kind: snippet``; under GitHub Actions the first
findings also become error annotations. Uses only the standard library and every CPU core.

    python3 tools/guard/check_english.py            # whole repo
    python3 tools/guard/check_english.py a.md b/    # just these files / directories
"""

from __future__ import annotations

import argparse
import bisect
import fnmatch
import functools
import hashlib
import io
import os
import re
import struct
import subprocess
import sys
import time
import zipfile
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEGACY_HASHES = HERE / "legacy-names.sha256"
LEGACY_SALT = "frameworx-legacy:"
LEGACY_LEN = (4, 10)  # token lengths worth hashing

# Unicode blocks: Cyrillic, Supplement, Extended-C, Extended-A, Extended-B. Built from numbers so that
# this file itself contains no Cyrillic and no escape sequence the guard would flag.
RANGES = ((0x0400, 0x052F), (0x1C80, 0x1C8F), (0x2DE0, 0x2DFF), (0xA640, 0xA69F))
CYR_CLASS = "".join(f"{chr(a)}-{chr(b)}" for a, b in RANGES)
CYR_RUN = re.compile(f"[{CYR_CLASS}]+")
# Letters of the modern alphabets only (A..ya plus the Ukrainian/Belarusian extras): used where a
# false positive is likely (opaque binaries, 8-bit code pages) and we want real words, not noise.
LETTERS = "".join(chr(c) for c in (*range(0x0410, 0x0450), 0x0404, 0x0406, 0x0407, 0x0454, 0x0456, 0x0457))
LETTERS += chr(0x0490) + chr(0x0491) + chr(0x040E) + chr(0x045E) + chr(0x0401) + chr(0x0451)
WORD3 = re.compile(f"[{re.escape(LETTERS)}]{{3,}}")
UTF8_WORD = re.compile(
    b"(?:" + b"|".join(re.escape(ch.encode()) for ch in sorted(LETTERS)) + b"){4,}"
)  # four or more letters in a row inside binary data: about one false hit per 10^12 random bytes

# Escaped spellings, one family each so every regex starts with a literal (fast search) and only runs
# when its trigger occurs at all. Each yields the code points it encodes.
ESCAPES: tuple[tuple[str, re.Pattern[str], str], ...] = (
    ("\\u", re.compile(r"\\u([0-9a-fA-F]{4})"), "hex"),  # JSON, Python, JS
    ("\\U", re.compile(r"\\U\+?([0-9a-fA-F]{8}|(?<=\+)[0-9a-fA-F]{4})"), "hex"),  # Python, DXF
    ("&#", re.compile(r"&#(x[0-9a-fA-F]{2,6}|X[0-9a-fA-F]{2,6}|[0-9]{2,7});"), "ref"),  # XML / HTML
    ("\\X2\\", re.compile(r"\\X2\\((?:[0-9A-Fa-f]{4})+)\\X0\\"), "utf16"),  # STEP (ISO 10303-21)
    ("\\X4\\", re.compile(r"\\X4\\((?:[0-9A-Fa-f]{8})+)\\X0\\"), "utf32"),  # STEP
    ("%", re.compile(r"((?:%[0-9a-fA-F]{2}){2,})"), "pct"),  # URL percent-encoding of UTF-8
    ("\\x", re.compile(r"((?:\\x[0-9a-fA-F]{2}){2,})"), "bx"),  # Python bytes / C strings of UTF-8
)
ESCAPE_HINT = re.compile(r"[\\&%]")  # one cheap pass decides whether any family can match
TOKEN = re.compile(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+")  # splits snake_case, kebab-case and CamelCase
NOT_LETTER = bytes(c if chr(c).isascii() and chr(c).isalpha() else 32 for c in range(256))
PRINTABLE = re.compile(rb"[\x20-\x7e]{6,}")

ZIP_MAGIC = b"PK\x03\x04"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
GLB_MAGIC = b"glTF"
MAX_PER_FILE = 2000  # findings kept per file (all are counted)
MAX_ZIP_DEPTH = 3


def is_cyrillic_cp(cp: int) -> bool:
    return any(a <= cp <= b for a, b in RANGES)


def load_legacy() -> frozenset[str]:
    if not LEGACY_HASHES.exists():
        return frozenset()
    lines = LEGACY_HASHES.read_text(encoding="ascii").splitlines()
    return frozenset(x.strip() for x in lines if x.strip() and not x.startswith("#"))


LEGACY = load_legacy()


def legacy_hit(token: str) -> bool:
    return hashlib.sha256((LEGACY_SALT + token.lower()).encode()).hexdigest() in LEGACY


# ---------------------------------------------------------------------------------------- scanning


class Report:
    """Findings for one top-level file: (where, line, col, kind, snippet)."""

    def __init__(self, path: str) -> None:
        self.path = path
        self.rows: list[tuple[str, int, int, str, str]] = []
        self.total = 0

    def add(self, where: str, line: int, col: int, kind: str, snippet: str) -> None:
        self.total += 1
        if len(self.rows) < MAX_PER_FILE:
            self.rows.append((where, line, col, kind, snippet))


def _snippet(text: str, start: int, end: int, width: int = 100) -> str:
    a = text.rfind("\n", 0, start) + 1
    b = text.find("\n", end)
    b = len(text) if b < 0 else b
    line = text[a:b]
    if len(line) > width:
        lo = max(0, start - a - width // 3)
        line = ("..." if lo else "") + line[lo : lo + width] + "..."
    return line.strip()


def _decode_escape(kind: str, v: str) -> str:
    try:
        if kind == "hex":
            return chr(int(v, 16))
        if kind == "ref":
            return chr(int(v[1:], 16) if v[0] in "xX" else int(v))
        if kind == "utf16":
            return "".join(chr(int(v[i : i + 4], 16)) for i in range(0, len(v), 4))
        if kind == "utf32":
            return "".join(chr(int(v[i : i + 8], 16)) for i in range(0, len(v), 8))
        if kind == "pct":
            return bytes.fromhex(v.replace("%", "")).decode("utf-8", "ignore")
        if kind == "bx":
            return bytes.fromhex(v.replace("\\x", "")).decode("utf-8", "ignore")
    except (ValueError, OverflowError):
        pass
    return ""


def legacy_tokens(raw: bytes) -> set[str]:
    """Whole words (also inside snake_case / CamelCase) whose salted hash is on the retired list."""
    if not LEGACY:
        return set()
    lo, hi = LEGACY_LEN
    bad = set()
    for word in set(raw.translate(NOT_LETTER).split()):  # C speed: every ASCII letter run, once
        if len(word) < lo:
            continue
        for t in TOKEN.findall(word.decode("ascii")):
            if lo <= len(t) <= hi and legacy_hit(t):
                bad.add(t)
    return bad


def scan_text(rep: Report, where: str, text: str, raw: bytes | None = None) -> None:
    hits: list[tuple[int, int, str]] = []  # (start, end, kind)
    if not text.isascii():
        for m in CYR_RUN.finditer(text):
            hits.append((m.start(), m.end(), "cyrillic"))
    for trigger, rx, kind in ESCAPES if ESCAPE_HINT.search(text) else ():
        if trigger in text:
            for m in rx.finditer(text):
                if any(is_cyrillic_cp(ord(c)) for c in _decode_escape(kind, m.group(1))):
                    hits.append((m.start(), m.end(), "escaped cyrillic"))
    bad = legacy_tokens(raw if raw is not None else text.encode("utf-8", "replace"))
    if bad:
        for m in TOKEN.finditer(text):
            if m.group() in bad:
                hits.append((m.start(), m.end(), "legacy name"))
    if not hits:
        return
    hits.sort()
    starts = [0] + [m.end() for m in re.finditer("\n", text)]
    seen: set[tuple[int, str]] = set()
    for start, end, kind in hits:
        line = bisect.bisect_right(starts, start)
        if (line, kind) in seen:  # one finding per line and kind
            continue
        seen.add((line, kind))
        rep.add(where, line, start - starts[line - 1] + 1, kind, _snippet(text, start, end))


def scan_name(rep: Report, where: str, name: str) -> None:
    if CYR_RUN.search(name):
        rep.add(where, 0, 0, "cyrillic in name", name)
    if legacy_tokens(name.encode("utf-8", "replace")):
        rep.add(where, 0, 0, "legacy name in path", name)


def scan_opaque(rep: Report, where: str, data: bytes) -> None:
    """Binary we do not parse: look for real Cyrillic words in UTF-8, and legacy names in strings."""
    for m in UTF8_WORD.finditer(data):
        rep.add(where, 0, m.start(), "cyrillic in binary", m.group().decode("utf-8", "replace")[:60])
        if rep.total > MAX_PER_FILE:
            break
    if LEGACY:
        for m in PRINTABLE.finditer(data):
            if legacy_tokens(m.group()):
                rep.add(where, 0, m.start(), "legacy name in binary", m.group().decode("ascii")[:80])


def scan_png(rep: Report, where: str, data: bytes) -> None:
    pos = 8
    while pos + 8 <= len(data):
        length, ctype = struct.unpack(">I4s", data[pos : pos + 8])
        body = data[pos + 8 : pos + 8 + length]
        pos += 12 + length
        try:
            if ctype == b"tEXt":
                scan_text(rep, f"{where}[tEXt]", body.decode("latin-1"))
            elif ctype == b"zTXt":
                key, _, rest = body.partition(b"\0")
                scan_text(
                    rep, f"{where}[zTXt]", key.decode("latin-1") + " " + zlib.decompress(rest[1:]).decode("latin-1")
                )
            elif ctype == b"iTXt":
                key, _, rest = body.partition(b"\0")
                flag, rest = rest[0], rest[2:]
                lang, _, rest = rest.partition(b"\0")
                tkey, _, text = rest.partition(b"\0")
                if flag:
                    text = zlib.decompress(text)
                scan_text(rep, f"{where}[iTXt]", b" ".join((key, lang, tkey, text)).decode("utf-8", "replace"))
            elif ctype in (b"eXIf",):
                scan_opaque(rep, f"{where}[eXIf]", body)
            elif ctype == b"IEND":
                break
        except (zlib.error, IndexError, UnicodeDecodeError):
            rep.add(where, 0, pos, "unreadable png text chunk", ctype.decode("latin-1"))


def scan_glb(rep: Report, where: str, data: bytes) -> None:
    pos = 12
    while pos + 8 <= len(data):
        length, ctype = struct.unpack("<I4s", data[pos : pos + 8])
        if ctype == b"JSON":
            scan_text(rep, f"{where}[json]", data[pos + 8 : pos + 8 + length].decode("utf-8", "replace"))
        pos += 8 + length


def is_binary_stl(data: bytes) -> bool:
    if len(data) < 84:
        return False
    (n,) = struct.unpack("<I", data[80:84])
    return len(data) == 84 + 50 * n


def scan_bytes(rep: Report, where: str, data: bytes, depth: int = 0) -> None:
    head = data[:8]
    if head.startswith(ZIP_MAGIC) and depth < MAX_ZIP_DEPTH:
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as zf:
                for info in zf.infolist():
                    if info.is_dir():
                        continue
                    inner = f"{where}!{info.filename}"
                    scan_name(rep, inner, info.filename)
                    scan_bytes(rep, inner, zf.read(info), depth + 1)
        except (zipfile.BadZipFile, NotImplementedError, OSError, EOFError, zlib.error) as exc:
            rep.add(where, 0, 0, "unreadable zip", str(exc)[:80])
        return
    if head == PNG_MAGIC:
        scan_png(rep, where, data)
        return
    if head.startswith(GLB_MAGIC):
        scan_glb(rep, where, data)
        return
    if is_binary_stl(data) and b"\0" in data[:65536]:  # ASCII STL never contains NUL
        scan_text(rep, f"{where}[stl header]", data[:80].rstrip(b"\0 ").decode("utf-8", "replace"))
        return
    if b"\0" in data[:65536]:
        scan_opaque(rep, where, data)
        return
    if data.isascii():
        scan_text(rep, where, data.decode("ascii"), data)
        return
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        text = data.decode("utf-8", "replace")
        legacy = data.decode("cp1251", "replace")
        for m in WORD3.finditer(legacy):
            line = legacy.count("\n", 0, m.start()) + 1
            rep.add(where, line, 0, "cp1251 cyrillic", "not UTF-8: looks like a legacy Cyrillic code page")
            break
    scan_text(rep, where, text, data)


def scan_file(path: str, root: str = ".") -> Report:
    rep = Report(path)
    scan_name(rep, path, path)
    try:
        data = (Path(root) / path).read_bytes()
    except OSError as exc:
        rep.add(path, 0, 0, "unreadable", str(exc))
        return rep
    scan_bytes(rep, path, data)
    return rep


# ---------------------------------------------------------------------------------------- files


def git_files(root: Path, paths: list[str]) -> list[str] | None:
    cmd = ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *paths]
    try:
        out = subprocess.run(cmd, check=True, capture_output=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    files = sorted({p for p in out.decode("utf-8", "surrogateescape").split("\0") if p})
    return [p for p in files if (root / p).is_file() and not (root / p).is_symlink()]


def walk_files(base: Path, root: Path) -> list[str]:
    skip = {".git", "node_modules", ".venv", "__pycache__", ".astro"}
    out = []
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in dirnames if d not in skip]
        out.extend(os.path.relpath(os.path.join(dirpath, f), root) for f in filenames)
    return sorted(out)


def collect(root: Path, paths: list[str]) -> list[str]:
    """Whole repo by default; a file named on the command line is scanned even if git ignores it."""
    if not paths:
        files = git_files(root, [])
        return files if files is not None else walk_files(root, root)
    out: set[str] = set()
    for p in paths:
        full = root / p
        if full.is_file():
            out.add(p)
        elif full.is_dir():
            out.update(git_files(root, [p]) or walk_files(full, root))
        else:
            print(f"english guard: no such file or directory: {p}", file=sys.stderr)
    return sorted(out)


def annotate(path: str, line: int, col: int, msg: str) -> None:
    def esc(s: str) -> str:
        return s.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A").replace(",", "%2C").replace(":", "%3A")

    loc = f"file={esc(path)}" + (f",line={line}" if line else "") + (f",col={col}" if line and col else "")
    print(f"::error {loc},title=English guard::{msg.replace(chr(10), ' ')}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", help="files or directories (default: the whole repository)")
    ap.add_argument("--root", type=Path, default=None, help="repository root (default: git toplevel)")
    ap.add_argument("--exclude", action="append", default=[], metavar="GLOB", help="skip matching paths")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--max-print", type=int, default=12, help="findings printed per file (all are counted)")
    ap.add_argument("--summary-only", action="store_true", help="print one line per file")
    ap.add_argument("--no-legacy", action="store_true", help="skip the retired-name check")
    args = ap.parse_args(argv)

    if args.no_legacy:
        global LEGACY
        LEGACY = frozenset()
    root = args.root
    if root is None:
        try:
            top = subprocess.run(["git", "rev-parse", "--show-toplevel"], check=True, capture_output=True, text=True)
            root = Path(top.stdout.strip())
        except (OSError, subprocess.CalledProcessError):
            root = Path.cwd()
    root = root.resolve()
    rel = []
    for p in args.paths:
        rp = Path(p).resolve()
        rel.append(os.path.relpath(rp, root) if rp.is_relative_to(root) else str(rp))
    files = [f for f in collect(root, rel) if not any(fnmatch.fnmatch(f, g) for g in args.exclude)]
    if not files:
        print("english guard: nothing to scan")
        return 0

    t0 = time.monotonic()
    sizes = {f: (root / f).stat().st_size for f in files}
    by_size = sorted(files, key=lambda f: -sizes[f])  # big files first keeps every worker busy
    scan = functools.partial(scan_file, root=str(root))
    if args.jobs > 1 and len(files) > 32:
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            reports = list(pool.map(scan, by_size, chunksize=4))
    else:
        reports = [scan(f) for f in by_size]
    elapsed = time.monotonic() - t0
    size_mb = sum(sizes.values()) / 1e6

    bad = sorted((r for r in reports if r.total), key=lambda r: r.path)
    gha = os.environ.get("GITHUB_ACTIONS") == "true"
    annotations = 0
    for r in bad:
        kinds: dict[str, int] = {}
        for _, _, _, kind, _ in r.rows:
            kinds[kind] = kinds.get(kind, 0) + 1
        if args.summary_only:
            print(f"{r.path}: {r.total} finding(s) [{', '.join(f'{k} x{n}' for k, n in sorted(kinds.items()))}]")
            continue
        for where, line, col, kind, snippet in r.rows[: args.max_print]:
            loc = f"{where}:{line}:{col}" if line else where
            print(f"{loc}: {kind}: {snippet}")
            if gha and annotations < 50:
                annotate(r.path, line if where == r.path else 0, col, f"{kind} in {where}: {snippet[:120]}")
                annotations += 1
        if r.total > args.max_print:
            print(f"{r.path}: ... and {r.total - args.max_print} more finding(s) in this file")

    total = sum(r.total for r in bad)
    verdict = "FAIL" if bad else "OK"
    print(
        f"english guard: {verdict}: {total} finding(s) in {len(bad)} of {len(files)} files "
        f"({size_mb:.0f} MB scanned in {elapsed:.1f} s, legacy-name check {'on' if LEGACY else 'off'})"
    )
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
