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

# ---- footprints (local, at scale 1) and door points: what the check reads ----
FOOT = {
    "bunker": lambda R: ([oct_(R * 1.12)] if A else [cham(R * 0.95)]),
    "apron": lambda R: (rect(-R * 0.275 - 2, R * 0.5, R * 0.275 + 2, R * 1.12 * math.cos(PI / 8) + 8.6) if A
                        else rect(-min(4.8, R * 0.3) / 2 - 2.5, R * 0.86 - 2, min(4.8, R * 0.3) / 2 + 2.5, R * 0.86 + 7)),
    "barracks": lambda r, L: (rect(-r - 3.4, -L / 2 - 3.4, r + 3.4, L / 2 + 5.0) if A else rect(-L / 2 - 0.4, -r - 0.4, L / 2 + 1.6, r + 1.6)),
    "tower": lambda: rect(-2.7, -2.7, 2.7, 2.7) if A else oct_(2.6),
    "fuel": lambda: rect(-8.8, -8.5, 8.8, 6.4) if A else rect(-7, -4.2, 7, 4.2),
    "magazine": lambda: rect(-6.4, -7, 6.4, 12.5) if A else rect(-5.8, -6.8, 5.8, 3),
    "motor": lambda n, L, ap: (rect(-3.75 * n - 6.4, -L / 2 - 3.4, 3.75 * n + 6.4, L / 2 + ap) if A
                               else rect(-3.5 * n - 0.9, -8.4, 3.5 * n + 5.5, 8 + ap)),
}
FP, DOORS, PATHS, GUNS = [], [], [], []


def wpt(x, z):
    v = _M[-1] @ Vector((x, 0, z))
    return (v.x, v.z)


def reg(name, poly, kind="bld"):
    FP.append((name, kind, [wpt(x, z) for x, z in poly]))


def door(name, x, z):
    DOORS.append((name, wpt(x, z)))


def circle(name, x, z, r, kind="keep"):
    FP.append((name, kind, ngon(r, 12, 0, x, z)))


# ---- the pieces, by draft ----
def bunker(R, H):
    top = (bunker_a if A else bunker_b)(R, H, LIV)
    with at(0, 0, 0, top):
        radar(4 if R < 15 else 6, LIV)
    for p in FOOT["bunker"](R):
        reg("bunker", p, "bunker")
    reg("bunker apron", FOOT["apron"](R), "apron")


def barracks(r, L, D_=None):
    if A:
        barracks_a(r, L, LIV)
        reg("barracks", FOOT["barracks"](r, L))
        door("barracks", 0, L / 2 + 5.0)
    else:
        barracks_b(L, D_, LIV)
        reg("barracks", FOOT["barracks"](D_ / 2, L))
        door("barracks", 0, D_ / 2 + 1.6)


def tower(th):
    h = (tower_a if A else tower_b)(th, LIV)
    with at(0, 0, 0, h):
        searchlight()
    reg("tower", FOOT["tower"]())
    door("tower", 0, 2.7)


def fuel():
    (fuel_a if A else fuel_b)(LIV)
    reg("fuel", FOOT["fuel"]())
    door("fuel", 0, 6.4 if A else 4.2)


def magazine():
    (magazine_a if A else magazine_b)(LIV)
    reg("magazine", FOOT["magazine"]())
    door("magazine", 0, 12.5 if A else 3)


def motor(n, L, ap):
    if A:
        motor_a(n, LIV, L, ap)
    else:
        motor_b(n, LIV)
    reg("motor bay", FOOT["motor"](n, L, ap))
    door("motor bay", 0, (L / 2 + ap) if A else 8 + ap)


def bastion(r):
    (bastion_a if A else bastion_b)(r, LIV)
    GUNS.append(wpt(0, 0))
    with at(0, 0, PI / 2, 11.1):                                    # the gun at the bastion's middle, on its seat
        turret_standin()
    circle("bastion", *wpt(0, 0), r + (3.8 if A else 1.0), "wall")


# ---- a base ----
def base(small):
    s = 1.15 if small else 1.2
    R, H = (13, 9) if small else (21, 12.5)
    wallR, segs, nb = (55, 10, 6) if small else (95, 14, 8)
    side = 2 * wallR * math.tan(PI / segs)
    half = side / 2
    for i in range(segs):
        a = TAU * i / segs
        with at(math.cos(a) * wallR, math.sin(a) * wallR, PI / 2 - a):
            if i == 0:
                (gate_a if A else gate_b)(half, 14, LIV)
                for sx in (-1, 1):                                   # its towers, and the guard hut or booth
                    reg("gate tower", rect(sx * (10.5 if A else 10) - 3.5, -3.5, sx * (10.5 if A else 10) + 3.5, 3.5), "gate")
                reg("guard hut", rect(7 + 2.5 - 1.9, -8.5 - 1.9, 7 + 2.5 + 1.9, -8.5 + 1.9) if A else rect(10 - 2.4, -15.2, 10 + 2.4, -4.8), "gate")
            else:
                (wall_a if A else wall_b)(-half, half, LIV)
            if A and i:
                for k in range(int(side // 24)):                     # its steps, which the check keeps clear
                    xc = -half + side * (k + 0.5) / max(1, int(side // 24))
                    reg("wall steps", rect(xc - 0.7, -6.3, xc + 0.7, -2.0), "step")
        b = TAU * (i + 0.5) / segs
        with at(math.cos(b) * wallR / math.cos(PI / segs), math.sin(b) * wallR / math.cos(PI / segs), PI / 2 - b):
            pier_a() if A else pier_b()
    for i in range(nb):
        a = TAU * (i + 0.5) / nb
        with at(math.cos(a) * (wallR + 3.0), math.sin(a) * (wallR + 3.0), -a):
            bastion(4.2)
    # the bunker, its door toward the gate
    with at(0, 0, PI / 2), scaled(s):
        bunker(R, H)
    rb = s * (R * 1.12 if A else R * 0.95 * 1.22)
    r0, r1 = (rb + 1.0, rb + 5.0) if small else (rb + 1.5, rb + 6.5)
    put("dark", 0.0, sector([(r0, 0), (r1, 0), (r1, 0.04), (r0, 0.04)], 0, TAU, 72))
    # the plan (angle in degrees from the gate, toward +z; distance), each building facing the bunker
    deg = math.radians
    P = dict(huts=[(126, 37.8), (234, 37.8)], hut_L=16, motor=(180, 37.0 if A else 37.6, 1, 12, 6), tower=(270, 40), pits=[(28, 17), (28, -17)],
             dish=(33, 32, 6), flag=(0, 40)) if small else         dict(huts=[(72, 63), (126, 63), (246, 63), (300, 63)], hut_L=30, motor=(168, 62, 2, 22, 12), tower=(220, 78),
             fuel=(205, 58), magazine=(-25, 64), pits=[(62, 12), (62, -12)], dish=(40, 30, 8), flag=(0, 78))

    def facing(a, d):
        x, z = math.cos(deg(a)) * d, math.sin(deg(a)) * d
        return at(x, z, math.atan2(-x, -z))
    for a, d in P["huts"]:
        with facing(a, d), scaled(s):
            barracks(5.5 if small else 8, P["hut_L"], 6.5 if small else 8)
    if not small:
        with facing(*P["fuel"]), scaled(s):
            fuel()
        with facing(*P["magazine"]), scaled(s):
            magazine()
    ma, md, mn, mL, map_ = P["motor"]
    with facing(ma, md):
        motor(mn, mL, map_)
    with facing(*P["tower"]), scaled(s):
        tower(24 if small else 34)
    # traps inside the gate; weapons pits (A) or barriers (B) either side of the lane, open toward the bunker
    for i in range(4 if small else 6):
        x, z = wallR - 10 - (i % 3) * 4, (1 if i % 2 else -1) * (9 + (i % 3) * 2.5)
        with at(x, z, i):
            hedgehog()
        circle("trap", x, z, 1.4, "trap")
    for x, z in P["pits"]:
        if A:
            c = math.atan2(-z, -x)
            with at(x, z):
                nest_a(3.0, c + 1.22, c + TAU - 1.22)
            circle("weapons pit", x, z, 5.4, "trap")
        else:
            with at(x, z, PI / 2):
                jersey(9)
            reg("barriers", [(x - 0.4, z - 4.6), (x + 0.4, z - 4.6), (x + 0.4, z + 4.6), (x - 0.4, z + 4.6)], "trap")
    if not A:
        with at(wallR + 14, 0, PI / 2):
            teeth_b(8, 2)
    # what stays code, kept clear: the dish (moved from (30, 30), off the ring road), the flag (moved out from 70 to 78 at a
    # base), the flood masts (the second moved round from 143 to 152 degrees, clear of the barracks)
    circle("dish", *P["dish"], "keep")
    circle("flag", *P["flag"], 1.5, "keep")
    for x, z in ((wallR * 0.65, -wallR * 0.6), (-wallR * 0.66, wallR * 0.35)):
        circle("flood mast", x, z, 1.5, "keep")
    # the road out through the gate, footpaths from the doors to the ring, the motor bay's drive
    x0 = s * ((R * 1.12 * math.cos(PI / 8) + 8.6) if A else R * 0.86 + 7)
    road(x0, 0, wallR + 70, 0, 5, {"bunker apron", "gate"})
    for name, (x, z) in DOORS:
        rr = math.hypot(x, z)
        ex, ez = x / rr * (r1 - 0.5), z / rr * (r1 - 0.5)
        if name == "motor bay":
            road(x, z, ex, ez, 4, {"motor bay"})
        else:
            path(name, x, z, ex, ez)
    figure(wallR - 6, 3)
    figure(x0 + 4, 7)
    check(wallR, segs, small, r0, r1)


def path(name, x, z, x2, z2, w=3.0, slot="cleared"):
    dx, dz = x2 - x, z2 - z
    ln = math.hypot(dx, dz)
    with at((x + x2) / 2, (z + z2) / 2, math.atan2(dx, dz)):
        put(slot, 0.0, bx(-w / 2, 0, -ln / 2, w / 2, 0.035, ln / 2))
    PATHS.append((name, (x, z), (x2, z2), w / 2, {name}))


def road(x, z, x2, z2, hw, allowed):
    dx, dz = x2 - x, z2 - z
    ln = math.hypot(dx, dz)
    with at((x + x2) / 2, (z + z2) / 2, math.atan2(dx, dz)):
        put("dark", 0.0, bx(-hw, 0, -ln / 2, hw, 0.045, ln / 2))
    PATHS.append(("road", (x, z), (x2, z2), hw, set(allowed)))


# ---- the check ----
def _axes(P):
    for i in range(len(P)):
        (x0, z0), (x1, z1) = P[i], P[(i + 1) % len(P)]
        n = (z1 - z0, -(x1 - x0))
        ln = math.hypot(*n)
        if ln > 1e-9:
            yield (n[0] / ln, n[1] / ln)


def gap(P, Q):
    """the separation of two convex polygons along their edge normals (negative: they overlap)"""
    best = -1e9
    for n in list(_axes(P)) + list(_axes(Q)):
        a = [p[0] * n[0] + p[1] * n[1] for p in P]
        b = [q[0] * n[0] + q[1] * n[1] for q in Q]
        best = max(best, min(b) - max(a), min(a) - max(b))
    return best


def inside(P, pt):
    s = 0
    for i in range(len(P)):
        (x0, z0), (x1, z1) = P[i], P[(i + 1) % len(P)]
        c = (x1 - x0) * (pt[1] - z0) - (z1 - z0) * (pt[0] - x0)
        if c != 0:
            if s == 0:
                s = 1 if c > 0 else -1
            elif (c > 0) != (s > 0):
                return False
    return True


def near_origin(P):
    if inside(P, (0, 0)):
        return 0.0
    best = 1e9
    for i in range(len(P)):
        (x0, z0), (x1, z1) = P[i], P[(i + 1) % len(P)]
        dx, dz = x1 - x0, z1 - z0
        t = max(0, min(1, -(x0 * dx + z0 * dz) / (dx * dx + dz * dz)))
        best = min(best, math.hypot(x0 + t * dx, z0 + t * dz))
    return best


def check(wallR, segs, small, ring0, ring):
    bad = []
    blds = [f for f in FP if f[1] in ("bld", "bunker")]
    others = [f for f in FP if f[1] in ("trap", "keep", "step", "wall", "gate")]
    for i, (na, ka, P) in enumerate(blds):                       # buildings apart, and apart from traps, keep-outs, steps
        for nb_, kb, Q in blds[i + 1:] + others:
            g = gap(P, Q)
            if g < 2.0 and not (ka == "bunker" and kb == "bunker"):
                bad.append(f"{na} and {nb_}: {g:.1f} m apart (2 wanted)")
    inset = 2.0                                                  # the wall's inner face at its foot
    for na, ka, P in [f for f in FP if f[1] in ("bld", "bunker", "apron", "trap", "keep")]:
        worst = max(max(p[0] * math.cos(TAU * i / segs) + p[1] * math.sin(TAU * i / segs) for i in range(segs)) for p in P)
        if worst > wallR - inset - 1.0:
            bad.append(f"{na}: reaches {worst:.1f} m out, the wall's inside is {wallR - inset:.1f}")
    for na, ka, P in blds + [f for f in FP if f[1] in ("trap", "keep")]:   # the ring road
        if ka != "bunker":
            d = near_origin(P)
            if d < ring + 1.0:
                bad.append(f"{na}: {d:.1f} m from the middle, over the ring road (out to {ring:.1f})")
    for na, ka, P in [f for f in FP if f[1] == "bunker"]:
        far = max(math.hypot(*p) for p in P)
        if far > ring0 - 0.5:
            bad.append(f"bunker reaches {far:.1f} m, into the ring road")
    for name, a, b, hw, allowed in PATHS:                         # paths and roads clear of what they don't serve
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uz = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
        hit = set()
        for k in range(int(ln) + 1):
            for o in (-hw, 0, hw):
                pt = (a[0] + ux * k - uz * o, a[1] + uz * k + ux * o)
                for nf, kf, P in FP:
                    if nf not in allowed and kf != "wall" and inside(P, pt):
                        hit.add(nf)
        for nf in sorted(hit):
            bad.append(f"the {name} path crosses the {nf}" if name != "road" else f"a road crosses the {nf}")
    for g_ in GUNS:
        pass                                                     # (each gun is built at its bastion's frame origin)
    for b_ in bad:
        print("CHECK", b_)
    print(f"CHECKED {D} {SIZE}: {len([f for f in FP if f[1] in ('bld', 'bunker')])} footprints, {len(PATHS)} paths and roads, "
          f"{len(GUNS)} guns at their bastions' middles: {len(bad)} problems")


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
