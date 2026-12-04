# PROPOSAL: a military base stood up from one draft of the military kit (tools/blender/military_kit.py, docs/military-proposals),
# on today's plan (world.js buildMilitary, settlements.js dressBase) with the revisions: the wall a closed polygon (corner
# piers where its runs meet: today's segments leave gaps of about 4 m), the gap at +x a gate, each bastion's gun at its
# middle, the buildings 1.2 times today's size (1.15 at a post), the bunker's door toward the gate, a motor bay, a ring road
# round the bunker with a road from it out through the gate, footpaths from every door to the ring.
#
#   MIL_DRAFT=a|b MIL_SIZE=base|post MIL_LIV=vostok|daedalus MIL_SET=base|pieces
#   MOONRUNNER_REPO=<repo> blender -b --factory-startup --python tools/blender/proposals/military_base.py
#   (preview_military.py builds each and renders the review pictures)
#
# base: a whole base (Bastion Vostok-9 and Daedalus Citadel are `base`, Vostok-4 and the Forward Post `post`). pieces: the
# draft's pieces lined up. A base prints its layout check (CHECK lines, then a summary): every building's footprint against
# every other (2 m apart at least), against the wall's inside (and A's steps) and against the ring road; every path and road
# against every footprint it isn't meant to reach; the guns on their seats. A concept for review: nothing here is exported.
# The dish (Blender already) and the flood masts and flag (shared props) are left out; their places are kept clear.

import bpy, math, os
from mathutils import Vector

REPO = os.environ.get("MOONRUNNER_REPO") or os.path.abspath(os.path.join(os.path.dirname(globals().get("__file__", ".")), "..", "..", ".."))
COLL = "MilitaryBase"
exec(open(os.path.join(REPO, "tools", "blender", "military_kit.py"), encoding="utf-8").read(), globals())

D = os.environ.get("MIL_DRAFT", "a")
SIZE = os.environ.get("MIL_SIZE", "base")
LIV = os.environ.get("MIL_LIV", "vostok")
SET = os.environ.get("MIL_SET", "base")
ROOT = pivot(f"military_{D}_{SIZE}_{LIV}", (0, 0, 0), None, proposal=D)
A = D == "a"

exec(open(os.path.join(REPO, "tools", "blender", "military_plan.py"), encoding="utf-8").read(), globals())


def pieces():
    with at(0, 0):
        with scaled(1.2):
            bunker(21, 12.5)
        figure(6, 36)
    with at(-52, -4), scaled(1.2):
        barracks(8, 30, 8)
    figure(-46, 26)
    with at(50, 0), scaled(1.2):
        tower(34)
    figure(55, 4)
    with at(0, -75):
        (wall_a if A else wall_b)(-30, 30, LIV)
        with at(30, 0, PI / 2 - math.radians(-12)):
            pier_a() if A else pier_b()
        with at(40, 3.0, 0):
            bastion(4.2)
        figure(-8, 4)
    with at(-70, -75):
        (gate_a if A else gate_b)(22, 14, LIV)
    with at(80, -40), scaled(1.2):
        fuel()
    with at(80, -68), scaled(1.2):
        magazine()
    with at(-100, -10):
        motor(2, 22, 12)
    figure(-92, 26)
    with at(84, 24):
        for i in range(3):
            with at(i * 3.2, 0, i):
                hedgehog()
        if A:
            with at(0, 6):
                nest_a(2.8, 0.3, 4.2)
        else:
            with at(0, 6):
                teeth_b(4, 2)
            with at(0, 14):
                jersey(9)


if SET == "pieces":
    pieces()
else:
    base(SIZE == "post")

OBJS = flush_all(ROOT, "mb_")
print("military:", D, SIZE, LIV, SET, tri_count(OBJS), "triangles")
