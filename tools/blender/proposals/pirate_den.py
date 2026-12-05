# PROPOSAL: a pirate den stood up from one draft of the pirate kit (tools/blender/pirate_kit.py, docs/pirate-proposals), on
# the spots the game keeps (world.js buildGulch, buildCamp; enemies.js setupCore): a den's flag at (20, 20) and its signal
# pylon at (24, 24), the heat lamps on a ring at 60 m; a camp's flag at the middle, its fire at (0, 8), its pylon at (0, 18),
# its three lamps on a ring at 14 m.
#
#   PIR_DRAFT=a|b PIR_SET=den|hold|camp|pieces
#   MOONRUNNER_REPO=<repo> blender -b --factory-startup --python tools/blender/proposals/pirate_den.py
#   (preview_pirate.py builds each and renders the review pictures)
#
# The plan is ../pirate_plan.py. den: Scrapjaw Gulch, Blackrock Den and Gloom Harbor (one plan; the game turns it per
# den). hold: Rustmoon Hold, its ring of wrecks (A) or of containers (B) at 78 m with gates. camp: a pirate camp. pieces:
# the draft's pieces lined up. Each set prints its layout check (CHECK lines, then a summary): every footprint at least 2 m from every other, the kept
# spots clear, the light strings' poles and wires clear of what they pass. For review: nothing here is exported (the game's
# are build_pirate.py's).
# The stolen cargo stands in as plain boxes (in the game, the standard cargo container).

import bpy, math, os
from mathutils import Vector

REPO = os.environ.get("MOONRUNNER_REPO") or os.path.abspath(os.path.join(os.path.dirname(globals().get("__file__", ".")), "..", "..", ".."))
COLL = "PirateDen"
exec(open(os.path.join(REPO, "tools", "blender", "pirate_kit.py"), encoding="utf-8").read(), globals())

D = os.environ.get("PIR_DRAFT", "a")
SET = os.environ.get("PIR_SET", "den")
A = D == "a"
ROOT = pivot(f"pirate_{D}_{SET}", (0, 0, 0), None, proposal=D)
exec(open(os.path.join(REPO, "tools", "blender", "pirate_plan.py"), encoding="utf-8").read(), globals())
if SET == "pieces":
    pieces()
elif SET == "camp":
    camp()
    check(f"{D} camp")
elif SET == "hold":
    den(hold=True)
    hold_wall()
    check(f"{D} hold")
else:
    den()
    check(f"{D} den")

OBJS = flush_all(ROOT, "pd_")
print("pirate:", D, SET, tri_count(OBJS), "triangles")
