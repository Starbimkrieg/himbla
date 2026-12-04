# PROPOSAL: a military base stood up from one draft of the military kit (tools/blender/military_kit.py, docs/military-proposals),
# on today's plan (world.js buildMilitary, settlements.js dressBase): the wall ring with its gap at +x (now the gate), the
# gun bastions, the command bunker in the middle, barracks round the yard, the searchlight tower, fuel, ammo, traps, nests.
#
#   MIL_DRAFT=a|b MIL_SIZE=base|post MIL_LIV=vostok|daedalus MIL_SET=base|pieces
#   MOONRUNNER_REPO=<repo> blender -b --factory-startup --python tools/blender/proposals/military_base.py
#   (preview_military.py builds each and renders the review pictures)
#
# base: a whole base (Bastion Vostok-9 and Daedalus Citadel are `base`, Vostok-4 and the Forward Post `post`). pieces: the
# draft's pieces lined up. A concept for review: nothing here is exported. The dish (Blender already) and the flood masts
# and flag (shared props) are left out.

import bpy, math, os

REPO = os.environ.get("MOONRUNNER_REPO") or os.path.abspath(os.path.join(os.path.dirname(globals().get("__file__", ".")), "..", "..", ".."))
COLL = "MilitaryBase"
exec(open(os.path.join(REPO, "tools", "blender", "military_kit.py"), encoding="utf-8").read(), globals())

D = os.environ.get("MIL_DRAFT", "a")
SIZE = os.environ.get("MIL_SIZE", "base")
LIV = os.environ.get("MIL_LIV", "vostok")
SET = os.environ.get("MIL_SET", "base")
ROOT = pivot(f"military_{D}_{SIZE}_{LIV}", (0, 0, 0), None, proposal=D)

K = {
    "a": dict(bunker=bunker_a, barracks=lambda r, L: barracks_a(r, L, LIV), tower=tower_a, wall=wall_a, bastion=bastion_a, gate=gate_a,
              fuel=fuel_a, magazine=magazine_a),
    "b": dict(bunker=bunker_b, barracks=lambda r, L: barracks_b(L, 8 if r > 6 else 6.5, LIV), tower=tower_b, wall=wall_b, bastion=bastion_b,
              gate=gate_b, fuel=fuel_b, magazine=magazine_b),
}[D]


def traps(x, z, i):
    with at(x, z, i):
        if D == "a":
            hedgehog()
        else:
            hedgehog()


def base(small):
    R, H = (13, 9) if small else (21, 12.5)
    wallR, segs, nb = (55, 10, 6) if small else (95, 14, 8)
    seg_len = TAU * wallR / segs * 0.92
    for i in range(1, segs):
        a = TAU * i / segs
        with at(math.cos(a) * wallR, math.sin(a) * wallR, PI / 2 - a):
            K["wall"](-seg_len / 2, seg_len / 2, LIV)
    a1 = TAU / segs                                      # the gap at +x, from segment 1's near end to segment segs-1's
    half = wallR * math.sin(a1) - math.cos(a1) * seg_len / 2
    with at(wallR, 0, PI / 2):
        K["gate"](half, 14, LIV)
    for i in range(nb):
        a = TAU * (i + 0.5) / nb
        with at(math.cos(a) * (wallR + 3.0), math.sin(a) * (wallR + 3.0), -a + PI / 2 - PI / 2):
            K["bastion"](4.2, LIV)
            with at(4.2 * 0.45, 0, PI / 2, 11.1):
                turret_standin()
    # the bunker and its radar (door toward +z, as today)
    top = K["bunker"](R, H, LIV)
    with at(0, 0, 0, top):
        radar(4 if small else 6, LIV)
    # barracks round the yard, doors toward the bunker
    huts = [(2.1, 38), (-1.9, 37)] if small else [(1.25, 62), (2.2, 60), (-2.05, 61), (-1.05, 62)]
    for a, d in huts:
        x, z = math.cos(a) * d, math.sin(a) * d
        with at(x, z, math.atan2(-x, -z)):
            K["barracks"](5.5 if small else 8, 18 if small else 30)
    if not small:
        with at(-48, -18, PI / 2):
            K["fuel"](LIV)
        with at(52, 26, -PI / 2):
            K["magazine"](LIV)
    # the searchlight tower
    th = 24 if small else 34
    with at(-30, -30, PI / 4):
        h = K["tower"](th, LIV)
        with at(0, 0, 0, h):
            searchlight()
    # traps inside the gate, nests either side of the lane
    for i in range(4 if small else 6):
        traps(wallR - 10 - (i % 3) * 4, (1 if i % 2 else -1) * (9 + (i % 3) * 2.5), i)
    if D == "a":
        with at(wallR * 0.42, wallR * 0.3):
            nest_a(3.2, 0.3, 4.2)
        with at(wallR * 0.42, -wallR * 0.3):
            nest_a(2.6, 2.2, 6.0)
    else:
        with at(wallR * 0.42, wallR * 0.3, PI / 2):
            jersey(9)
        with at(wallR * 0.42, -wallR * 0.3, PI / 2):
            jersey(9)
        with at(wallR + 14, 0, PI / 2):
            teeth_b(8, 2)
    figure(wallR - 6, 3)
    figure(4, R * 1.2 + 6)


def pieces():
    with at(0, 0):
        top = K["bunker"](21, 12.5, LIV)
        with at(0, 0, 0, top):
            radar(6, LIV)
        figure(6, 32)
    with at(-48, -4):
        K["barracks"](8, 30)
        figure(4, 22)
    with at(46, 0):
        h = K["tower"](34, LIV)
        with at(0, 0, 0, h):
            searchlight()
        figure(5, 4)
    with at(0, -75):
        K["wall"](-30, 30, LIV)
        with at(38, 3.0, 0):
            K["bastion"](4.2, LIV)
            with at(4.2 * 0.45, 0, PI / 2, 11.1):
                turret_standin()
        figure(-8, 4)
    with at(-70, -75):
        K["gate"](22, 14, LIV)
    with at(76, -40):
        K["fuel"](LIV)
    with at(76, -64):
        K["magazine"](LIV)
    with at(80, 24):
        for i in range(3):
            with at(i * 3.2, 0, i):
                hedgehog()
        if D == "a":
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
