# PROPOSAL: the Meridian Exchange stood up from one draft of the Meridian kit (tools/blender/meridian_kit.py,
# docs/meridian-proposals) on the game's plan (layout A of docs/meridian-layouts.md; ../meridian_plan.py).
#
#   MER_DRAFT=a|b MER_SET=exchange|pieces MER_LAYOUT=bourse|ring|quarters|hub   (hub: the centrepiece A "Rotunda" or B "Halo")
#   MOONRUNNER_REPO=<repo> blender -b --factory-startup --python tools/blender/proposals/meridian.py
#   (preview_meridian.py builds each and renders the review pictures)
#
# exchange: the whole Exchange, with its layout check (CHECK lines, then a summary). pieces: the draft's tower, hall, gate,
# plaza and banners side by side. For review: nothing here is exported. What is already Blender or a shared prop stands in
# as plain shapes (the fountain, garage, yard and its containers, gantry, tower cranes, pads, masts, lamps); the lab dome
# is the Kepler kit's own and the turrets the game's.

import bpy, math, os

REPO = os.environ.get("MOONRUNNER_REPO") or os.path.abspath(os.path.join(os.path.dirname(globals().get("__file__", ".")), "..", "..", ".."))
COLL = "Meridian"
exec(open(os.path.join(REPO, "tools", "blender", "meridian_kit.py"), encoding="utf-8").read(), globals())

D = os.environ.get("MER_DRAFT", "a")
SET = os.environ.get("MER_SET", "exchange")
LAYOUT = os.environ.get("MER_LAYOUT", "bourse")
A = D == "a"
ROOT = pivot(f"meridian_{D}_{SET}_{LAYOUT}", (0, 0, 0), None, proposal=D)
exec(open(os.path.join(REPO, "tools", "blender", "meridian_plan.py"), encoding="utf-8").read(), globals())
if SET == "pieces":
    pieces()
elif LAYOUT == "ring":
    market_ring()
    check(f"{D} market ring", bourse=False)
elif LAYOUT == "hub":
    hub(centre=D)
    check(f"{D} hub", bourse=False)
elif LAYOUT == "quarters":
    quarters()
    check(f"{D} four quarters", bourse=False)
else:
    exchange()
    check(f"{D} exchange")

OBJS = flush_all(ROOT, "mx_")
print("meridian:", D, SET, tri_count(OBJS), "triangles")
