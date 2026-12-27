"""Tiger Beetle 7": a measured reconstruction of a commercial seven-inch frame, rebuilt from the A4
sheets the owner's own parts were traced on. Not affiliated with or endorsed by the maker of the
Tiger Beetle frame.

trace.py     scans -> data/reconstruction.json (outlines, cut-outs, holes, how well they agree)
model.py     the decisions on top of the tracing (datum, hole sizes, matched bolts, arm placement)
frame.py     the carbon parts and standoffs as solids
measure.py   volumes and areas that converge on the traced outlines (the kernel's defaults do not)
overlay.py   the model drawn back onto the scans
checks.py    fidelity to the tracing, and whether the parts go together
accessories  the printed kit

The renders, exports and print rules are shared with the other frames of this repository (the
`stinger` package); the geometry is this frame's own.
"""

from stinger import design

design.NAME = "Tiger Beetle 7-inch"
design.SLUG = "tigerbeetle"
design.DOCUMENT = "TigerBeetle-7inch"
design.EXTRA_COLORS.update(
    accent=(0.98, 0.55, 0.05),  # tiger orange
    tpu=(0.12, 0.12, 0.13),
    aluminium=(0.80, 0.55, 0.10),
    silver=(0.84, 0.85, 0.87),  # the protection sets: studio
    graphite=(0.24, 0.25, 0.27),
    concrete=(0.50, 0.50, 0.48),  # brutal
    sand=(0.72, 0.60, 0.40),  # crawler
)
