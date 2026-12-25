"""Hornet 5": the stylish sibling of Stinger.

Same hard points, same stack-up, same electronics, so every clearance and bolt check of
the Stinger engine applies unchanged. What is new is everything you see: swept wings on the
top plate, fishbone windows, a barbed stinger, pointed arm tips, and a TPU set in two colours.

Importing this package registers the design with the engine; nothing is built until asked.
"""

from stinger import accessories, design, frame

from hornet import profiles

design.NAME = "Hornet 5-inch"
design.SLUG = "hornet"
design.DOCUMENT = "Hornet-5inch"
design.EXTRA_COLORS.update(
    accent=(1.0, 0.42, 0.04),  # hornet orange: the parts that carry the look
    tpu=(0.15, 0.15, 0.17),  # black TPU: the quiet, functional parts
    aluminium=(0.78, 0.16, 0.10),  # red anodised standoffs
)

frame.SHEETS.update(profiles.SHEETS)
accessories.MODULES = (
    "nut_keeper",
    "hornet.accessories.head",
    "hornet.accessories.side_pod",
    "hornet.accessories.tail_fins",
    "hornet.accessories.claw",
    "hornet.accessories.stripe_pad",
    "gopro_mount",
    "gps_mast",
    "xt60_mount",
    "cap_holder",
    "wire_clip",
    "brace_skid",
)
