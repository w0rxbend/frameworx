"""blizzard check | service | analyse | export | render | all"""

import sys


def check() -> bool:
    from .checks import SECTIONS, report

    good = total = 0
    for name, run in SECTIONS.items():
        print(f"-- {name}", flush=True)
        rows = run()
        report(rows)
        good += sum(ok for _n, ok, _d in rows)
        total += len(rows)
    print(f"{good}/{total} checks pass")
    return good == total


def service() -> bool:
    """What each job costs on the finished aircraft, with its limit, and the camera's view."""
    from . import aircraft as X
    from .checks import report
    from .service import fov_rows, rows

    return report([*rows(X.every_job()), *fov_rows(X.view(), 0.0)])


def analyse() -> bool:
    from . import aircraft as X

    print(X.study_text())
    return True


def export() -> bool:
    from .export import export_all

    m = export_all()
    print(f"exported; carbon {m['carbon_mass_g']} g, prints {m['skin_mass_g']} g, hardware {m['hardware_mass_g']} g")
    return True


def render() -> bool:
    from .gallery import render_all

    print(f"{len(render_all())} pictures")
    return True


COMMANDS = {"check": check, "service": service, "analyse": analyse, "export": export, "render": render}


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd != "all" and cmd not in COMMANDS:
        print(__doc__, file=sys.stderr)
        return 2
    return 0 if all(COMMANDS[c]() for c in (COMMANDS if cmd == "all" else (cmd,))) else 1


if __name__ == "__main__":
    raise SystemExit(main())
