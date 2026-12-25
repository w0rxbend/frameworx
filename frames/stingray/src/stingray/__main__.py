"""stingray check | analyse | export | render | all"""

import sys


def check() -> bool:
    from stingray import accessories as ACC
    from stingray.checks import frame_checks, report, report_arm, skin_checks
    from stingray.fastening import fastening_checks

    ok = report(frame_checks())
    fastened = report(fastening_checks())
    bad = 0
    for acc in ACC.build_all():
        rows = ACC.check(acc)
        failed = [r for r in rows if not r[1]]
        bad += len(failed)
        print(f"{acc.name:22s} {len(rows) - len(failed)}/{len(rows)}")
        for r in failed:
            print(f"    FAIL {r[0]}: {r[2]}")
    clashes = ACC.clashes()
    print("printed parts clash:", clashes or "none")
    skin = report(skin_checks())
    arm = report_arm()  # last, so that it is the line in view
    return ok and fastened and not bad and not clashes and skin and arm


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd in ("check", "all") and not check():
        return 1
    if cmd in ("analyse", "all"):
        from stingray import analysis

        print(analysis.tables())
    if cmd in ("export", "all"):
        from stingray.export import export_all

        m = export_all()
        print(f"exported; carbon {m['carbon_mass_g']} g, skin {m['skin_mass_g']} g; FreeCAD: {m['freecad']}")
    if cmd in ("render", "all"):
        from stingray.gallery import render_all

        print(f"{len(render_all())} pictures")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
