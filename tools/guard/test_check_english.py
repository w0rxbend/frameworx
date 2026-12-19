"""Self-tests for the English guard (stdlib unittest; run: python3 -m unittest discover -s tools/guard).

Every Cyrillic sample is built from code points at run time, so this file stays clean itself.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import re
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_english as G

WORD = "".join(chr(c) for c in (0x0421, 0x0432, 0x0456, 0x0442))  # a four-letter word, built from numbers
FAKE = "zorblax"  # stands in for a retired name in these tests
# One synthetic stand-in per token length the guard hashes (4..10 letters), for the multi-name tests.
FAKES = ("qwyx", "zorbl", "vexkor", "glimtar", "brazolik", "quandrevo", "plixomrund")
# Retired-name batches in legacy-names.sha256: 15 with v1.0.0, 11 with v1.1.0 (the Armor Line and Coral).
RETIRED_AT_LEAST = 15 + 11
REPO = Path(__file__).resolve().parents[2]


def salted(token: str) -> str:
    return hashlib.sha256((G.LEGACY_SALT + token.lower()).encode()).hexdigest()


def kinds(rep: G.Report) -> list[str]:
    return [row[3] for row in rep.rows]


def scan(data: bytes, name: str = "sample.txt") -> G.Report:
    rep = G.Report(name)
    G.scan_bytes(rep, name, data)
    return rep


class TextTests(unittest.TestCase):
    def test_clean_english_passes(self) -> None:
        self.assertEqual(scan(b"Code in. Carbon out.\n3 x 5 mm, 25 % infill, \\n stays\n").total, 0)

    def test_plain_cyrillic_has_line_and_column(self) -> None:
        rep = scan(f"line one\nhello {WORD} world\n".encode())
        self.assertEqual(rep.total, 1)
        where, line, col, kind, _ = rep.rows[0]
        self.assertEqual((where, line, col, kind), ("sample.txt", 2, 7, "cyrillic"))

    def test_one_finding_per_line(self) -> None:
        self.assertEqual(scan(f"{WORD} {WORD} {WORD}\n".encode()).total, 1)

    def test_json_escape(self) -> None:
        data = json.dumps({"title": WORD}).encode()  # ensure_ascii hides it from a plain grep
        self.assertTrue(data.isascii())
        self.assertEqual(kinds(scan(data, "manifest.json")), ["escaped cyrillic"])

    def test_xml_reference_step_and_dxf_escapes(self) -> None:
        cp = ord(WORD[0])
        for sample in (f"<a n='&#{cp};'/>", f"<a n='&#x{cp:X};'/>", f"#1=PRODUCT('\\X2\\{cp:04X}\\X0\\');"):
            self.assertEqual(kinds(scan(sample.encode())), ["escaped cyrillic"], sample)
        self.assertEqual(kinds(scan(f"1\n\\U+{cp:04X}\n".encode())), ["escaped cyrillic"])

    def test_percent_and_byte_escapes(self) -> None:
        utf8 = WORD.encode()
        pct = "".join(f"%{b:02X}" for b in utf8)
        bx = "".join(f"\\x{b:02x}" for b in utf8)
        self.assertEqual(kinds(scan(f"https://example.org/{pct}".encode())), ["escaped cyrillic"])
        self.assertEqual(kinds(scan(f"b'{bx}'".encode())), ["escaped cyrillic"])

    def test_harmless_escapes_pass(self) -> None:
        self.assertEqual(scan(b'{"deg": "\\u00b0", "amp": "&#38;", "url": "a%20b", "x": "\\x41\\x42"}').total, 0)

    def test_cp1251_text(self) -> None:
        rep = scan(f"note: {WORD}\n".encode("cp1251"))
        self.assertIn("cp1251 cyrillic", kinds(rep))


class BinaryTests(unittest.TestCase):
    def test_zip_member_content_and_name(self) -> None:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("Document.xml", f'<Property name="Label"><String value="{WORD}"/></Property>')
            zf.writestr(f"{WORD}.brp", "DBRep_DrawableShape\n")
            zf.writestr("clean.xml", "<ok/>")
        rep = scan(buf.getvalue(), "Frame.FCStd")
        self.assertIn(("Frame.FCStd!Document.xml", "cyrillic"), [(r[0], r[3]) for r in rep.rows])
        self.assertIn("cyrillic in name", kinds(rep))

    def test_binary_stl_header(self) -> None:
        header = f"solid {WORD}".encode().ljust(80, b"\0")
        tri = struct.pack("<12fH", *([0.0] * 12), 0)
        rep = scan(header + struct.pack("<I", 2) + tri * 2, "part.stl")
        self.assertEqual([(r[0], r[3]) for r in rep.rows], [("part.stl[stl header]", "cyrillic")])

    def test_binary_stl_clean(self) -> None:
        header = b"solid arm_6mm_x4".ljust(80, b"\0")
        tri = struct.pack("<12fH", *([1.0] * 12), 0)
        self.assertEqual(scan(header + struct.pack("<I", 1) + tri, "part.stl").total, 0)

    def test_png_text_chunks(self) -> None:
        def chunk(kind: bytes, body: bytes) -> bytes:
            return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

        itxt = b"Title\0\0\0en\0\0" + WORD.encode()
        png = G.PNG_MAGIC + chunk(b"IHDR", bytes(13)) + chunk(b"iTXt", itxt) + chunk(b"IEND", b"")
        self.assertEqual(kinds(scan(png, "hero.png")), ["cyrillic"])

    def test_glb_json_chunk(self) -> None:
        doc = json.dumps({"nodes": [{"name": WORD}]}, ensure_ascii=False).encode()
        doc += b" " * (-len(doc) % 4)
        glb = b"glTF" + struct.pack("<II", 2, 12 + 8 + len(doc)) + struct.pack("<I4s", len(doc), b"JSON") + doc
        self.assertEqual(kinds(scan(glb, "m.glb")), ["cyrillic"])

    def test_opaque_binary_needs_a_real_word(self) -> None:
        noise = bytes(range(256)) * 64
        self.assertEqual(scan(b"\0" + noise, "blob.bin").total, 0)
        self.assertEqual(kinds(scan(b"\0\x01" + WORD.encode() + b"\0", "blob.bin")), ["cyrillic in binary"])


class LegacyNameTests(unittest.TestCase):
    def setUp(self) -> None:
        self.saved = G.LEGACY
        G.LEGACY = frozenset({hashlib.sha256((G.LEGACY_SALT + FAKE).encode()).hexdigest()})

    def tearDown(self) -> None:
        G.LEGACY = self.saved

    def test_whole_word_any_case_and_inside_identifiers(self) -> None:
        for sample in (FAKE, FAKE.upper(), FAKE.title() + "Frame", f"{FAKE}_7inch", f"{FAKE.title()}-5inch"):
            self.assertEqual(kinds(scan(f"x = '{sample}'\n".encode())), ["legacy name"], sample)

    def test_longer_words_do_not_match(self) -> None:
        self.assertEqual(scan(f"{FAKE}ification\n".encode()).total, 0)

    def test_in_paths_and_stl_headers(self) -> None:
        rep = G.Report(f"frames/{FAKE}-5inch/README.md")
        G.scan_name(rep, rep.path, rep.path)
        self.assertEqual(kinds(rep), ["legacy name in path"])
        header = f"solid {FAKE}_frame".encode().ljust(80, b"\0")
        stl = header + struct.pack("<I", 1) + struct.pack("<12fH", *([0.0] * 12), 0)
        self.assertEqual(kinds(scan(stl, "x.stl")), ["legacy name"])

    def test_cad_zip_member_names_and_content(self) -> None:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("Document.xml", f'<Property name="Label"><String value="{FAKE.title()}-7inch"/></Property>')
            zf.writestr(f"3D/Objects/{FAKE}_arm.model", "<model/>")
        rep = scan(buf.getvalue(), "Frame.3mf")
        self.assertIn(("Frame.3mf!Document.xml", "legacy name"), [(r[0], r[3]) for r in rep.rows])
        self.assertIn("legacy name in path", kinds(rep))

    def test_cli_flags_a_file_outside_the_root(self) -> None:
        with tempfile.TemporaryDirectory() as root, tempfile.TemporaryDirectory() as elsewhere:
            outside = Path(elsewhere).resolve() / "notes.md"
            outside.write_text(f"# Port notes\n\nThe {FAKE.title()} shell, renamed.\n")
            log = io.StringIO()
            with contextlib.redirect_stdout(log):
                self.assertEqual(G.main(["--root", root, "--jobs", "1", str(outside)]), 1)
            self.assertIn(f"{outside}:3:5: legacy name", log.getvalue())


class ManyLegacyNamesTests(unittest.TestCase):
    """Several retired names at once, one of every length the guard hashes (a v1.1-sized batch)."""

    def setUp(self) -> None:
        self.saved = G.LEGACY
        G.LEGACY = frozenset(salted(t) for t in FAKES)

    def tearDown(self) -> None:
        G.LEGACY = self.saved

    def test_stand_ins_cover_every_hashed_length(self) -> None:
        self.assertEqual(sorted(len(t) for t in FAKES), list(range(G.LEGACY_LEN[0], G.LEGACY_LEN[1] + 1)))

    def test_each_name_is_flagged_on_its_own_line(self) -> None:
        forms = ("{t}", "{T}Frame", "src/{t}/params.py", "{U}_7INCH", "{T}-7inch", "the {T} shell", "{t}.FCStd")
        lines = [forms[i % len(forms)].format(t=t, T=t.title(), U=t.upper()) for i, t in enumerate(FAKES)]
        rep = scan(("\n".join(["clean header", *lines, "clean footer"]) + "\n").encode())
        self.assertEqual(sorted(r[1] for r in rep.rows), list(range(2, 2 + len(FAKES))))
        self.assertEqual(set(kinds(rep)), {"legacy name"})

    def test_new_style_names_and_longer_words_pass(self) -> None:
        text = " ".join(f"{t}s {t}ification pre{t}" for t in FAKES) + " Griffin Fastback Armor Line\n"
        self.assertEqual(scan(text.encode()).total, 0)


class RepoTests(unittest.TestCase):
    def test_guard_and_its_tests_are_clean(self) -> None:
        for name in ("check_english.py", "test_check_english.py", "legacy-names.sha256"):
            rep = G.scan_file(str(Path(G.__file__).with_name(name)))
            self.assertEqual(rep.total, 0, rep.rows)

    def test_retired_list_is_well_formed(self) -> None:
        lines = [x.strip() for x in G.LEGACY_HASHES.read_text(encoding="ascii").splitlines()]
        entries = [x for x in lines if x and not x.startswith("#")]
        self.assertTrue(all(re.fullmatch(r"[0-9a-f]{64}", x) for x in entries), entries)
        self.assertEqual(len(entries), len(set(entries)), "duplicate hash in legacy-names.sha256")
        self.assertGreaterEqual(len(G.load_legacy()), RETIRED_AT_LEAST)

    def test_the_documented_recipe_matches_the_guard(self) -> None:
        header = G.LEGACY_HASHES.read_text(encoding="ascii")
        recipe = re.search(r"python3 -c '([^']+)' WORD", header)
        self.assertIsNotNone(recipe, "the 'Add one with' one-liner is missing from legacy-names.sha256")
        out = subprocess.run([sys.executable, "-c", recipe.group(1), FAKE.title()], capture_output=True, text=True)
        self.assertEqual(out.stdout.strip(), salted(FAKE))

    def test_current_frame_names_are_not_retired(self) -> None:
        """Catches a new name hashed by mistake: every slug, package, CLI and name of the catalog passes."""
        frames = sorted((REPO / "frames").glob("*/frame.json"))
        self.assertTrue(frames)
        for path in frames:
            meta = json.loads(path.read_text(encoding="utf-8"))
            words = " ".join(str(meta.get(k, "")) for k in ("slug", "name", "display_name", "package", "cli"))
            words += f" {path.parent.name} {meta.get('collection', '')}"
            self.assertEqual(G.legacy_tokens(words.encode()), set(), path)

    def test_cli_on_a_dirty_tree(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "ok.md").write_text("# fine\n")
            (root / "bad.md").write_text(f"# {WORD}\n")
            log = io.StringIO()
            with contextlib.redirect_stdout(log):
                self.assertEqual(G.main(["--root", tmp, str(root / "ok.md")]), 0)
                self.assertEqual(G.main(["--root", tmp, "--jobs", "1"]), 1)
            self.assertIn("bad.md:1:3: cyrillic", log.getvalue())
            self.assertNotIn("ok.md", log.getvalue())


if __name__ == "__main__":
    unittest.main()
