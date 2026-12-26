"""The arm study of arm_fea.py, solved so that its free cases can be trusted. This file wrote Fastback's arm_fea.json.

    uv run --frozen --with gmsh==5.0.0 --with scikit-fem==12.0.2 --with pypardiso==0.4.7 \
        python studies/arm_fea_steady.py            (from the frame's folder; the same arguments as arm_fea.py)

Why. When the body may move, the stiffness matrix is singular, and arm_fea.py makes it regular with a shift of 1e2
(1.6 Hz). With layers slipping that proved too little for frames/vulcan: the linear solver then missed by some percent,
and the modes came out as noise. Two runs of it there gave 91.0 and 221.9 Hz for `rolling_free`, 191.2 and 187.8 Hz for
`opposed`. arm_fea.py is one text in every frame that uses the half model, so it is left as it is. This file reads it
and changes three things, nothing of the model:

  the shift    1e5 (50 Hz). A shift moves no mode, it only says near which frequency the solver is exact
  the load     the stiffness at the motor is still solved at arm_fea.py's own shift, by conjugate gradients
  the proof    every mode that is written has to satisfy K x = w2 M x within RESIDUAL, or nothing is written

`--shift` takes another shift: 1e4 gives the same modes."""

import argparse
import sys
from pathlib import Path

SOURCE = Path(__file__).with_name("arm_fea.py")
RESIDUAL = 0.01  # |K x - w2 M x| / |K x|: the most that a written mode may have
CHANGES = [
    ("shifted = (k + 1e2 * m).tocsr()", "shifted = (k + SHIFT * m).tocsr()"),
    ("sigma=-1e2", "sigma=-SHIFT"),
    (
        "            kinds = self.sort(tie[:, keep] @ shapes[:, order][:, real])\n",
        "            kinds = self.sort(tie[:, keep] @ shapes[:, order][:, real])\n"
        "            PROVE(setup, bonded, high, k, m, lam[order][real], shapes[:, order][:, real], kinds)\n",
    ),
    (
        "u = np.ravel(tie[:, keep] @ solution((tie.T @ np.ravel(f.toarray()))[keep]))",
        "u = np.ravel(tie[:, keep] @ STATIC(k + 1e2 * m, (tie.T @ np.ravel(f.toarray()))[keep], solution))",
    ),
]


def prove(setup, bonded, high, k, m, lam, shapes, kinds) -> None:
    """The first mode of each kind is one that the study writes."""
    import numpy as np

    for kind in ("same", "other", "twist"):
        if kind in kinds:
            i = kinds.index(kind)
            x = shapes[:, i]
            left = np.linalg.norm(k @ x - lam[i] * (m @ x)) / np.linalg.norm(k @ x)
            hz = lam[i] ** 0.5 / (2 * np.pi)
            print(
                f"  {setup}, bonded {bonded}, motor's height {high}: {kind} {hz:.1f} Hz, residual {left:.0e}",
                flush=True,
            )
            if left > RESIDUAL:
                raise SystemExit("this mode is noise: try another --shift")


def static(k, load, solution):
    from scipy.sparse.linalg import LinearOperator, cg

    found, left = cg(k.tocsr(), load, rtol=1e-8, maxiter=200, M=LinearOperator(k.shape, solution))
    if left:
        raise SystemExit("the static load did not converge")
    return found


def main() -> None:
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--shift", type=float, default=1e5)
    args, sys.argv[1:] = ap.parse_known_args()
    text = SOURCE.read_text(encoding="utf-8")
    for old, new in CHANGES:
        if text.count(old) != 1:
            raise SystemExit(f"arm_fea.py has changed: {old!r}")
        text = text.replace(old, new)
    study = type(sys)("arm_fea")
    study.__dict__.update(__file__=str(SOURCE), SHIFT=args.shift, PROVE=prove, STATIC=static)
    sys.modules["arm_fea"] = study  # its dataclasses look their module up
    exec(compile(text, str(SOURCE), "exec"), study.__dict__)
    study.main()


if __name__ == "__main__":
    main()
