# The Helium-3 Exchange kit (docs/helium-proposals): the works and the office the Exchange is built from, in Meridian's
# style (style.md: cream and white, cyan trim, navy boards, gold lines; the machines in hazard yellow, as the Exchange's
# cranes). The works are today's (settlements.js buildHelium, all code-built) made whole and more of them: the bank being
# mined, the bucket-wheel excavator, the ore conveyor, the crusher house and the refinery hall, stacks, cold boxes, the
# radiator field, the derrick, the Horton spheres, pipe racks, the filling shed and canister racks. The office, the place's
# standout piece, in two drafts:
#
#   A, "Ledger": a slab of ten glass floors between cream fins on a glazed two-storey podium, the day's prices on a board
#      up its end, a glazed boardroom cantilevered off its top over the drive, the name on a frame on its roof.
#   B, "Holder": a round glass tower inside a guide frame of cyan columns and navy rings (a gas holder's), the live ticker
#      wrapped round the frame halfway up, and on top a great He-3 sphere in cream and gold.
#
# exec() it after meridian_kit.py (which execs military_kit.py and so kepler_kit.py: the frame at(), put(), the shapes,
# the collider and mark helpers, sign(), ticker_drum(), blinker(), lattice_mast()). three.js axes, metres; each piece is
# built at the origin of the current frame, its front toward +z.

import math
from contextlib import contextmanager
from mathutils import Vector, Matrix

HE_HEX = {
    "he3": 0x7DFF6A,      # the product's glow (today's canister rings and sphere bands)
    "rock": 0x6B6378,     # loose rock on the bank
    "ore": 0x8A8296,      # the bank (regolith)
}
HEX.update(HE_HEX)
GLOW_SLOTS.update({"he3": 3.0})
SLOT_COLORS.update({k: S(v) for k, v in HE_HEX.items()})


@contextmanager
def moving(role, **ex):
    """a part the game moves (the bucket wheel, the drill), under its own pivot at the current frame's origin; unlike
    turning(), the frame's turn is kept in the geometry and written to the pivot as `yaw` (the wheel's axle is the frame's
    x). In the drafts, in place"""
    if not BUILD[0]:
        yield
        return
    yaw = _yaw()
    p = _M[-1] @ Vector((0, 0, 0))
    _MARKS[0] += 1
    piv = pivot(f"{PFX}{role}{_MARKS[0]}", tuple(p), ROOT, role=role, yaw=round(yaw, 4), **ex)
    _M.append(Matrix.Rotation(yaw, 4, "Y") @ Matrix.Scale(_sc(), 4))
    try:
        with under(piv):
            yield
    finally:
        _M.pop()


def slab3(a, b, w, t, off=0.0):
    """a straight slab from point a to b (3D), w wide across (level), t thick below the line a-b, shifted off across"""
    a, b = Vector(a), Vector(b)
    d = b - a
    side = Vector((d.z, 0, -d.x)).normalized()
    c0 = side * (off - w / 2)
    c1 = side * (off + w / 2)
    dn = Vector((0, -t, 0))
    v = [a + c0, a + c1, b + c1, b + c0, a + c0 + dn, a + c1 + dn, b + c1 + dn, b + c0 + dn]
    f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    return [tuple(p) for p in v], f


def cage_ladder(x, z, y0, y1, yaw=0.0, hoops=True):
    """a fixed ladder up a face at (x, z) facing out along the frame's yaw (its rungs across), hooped above 3 m"""
    with at(x, z, yaw):
        for sx in (-0.23, 0.23):
            put("steel", 0.0, strut((sx, y0, 0), (sx, y1 + 1.0, 0), 0.035, 4))
        y = y0 + 0.3
        while y < y1 + 0.05:
            put("steel", 0.0, strut((-0.23, y, 0), (0.23, y, 0), 0.02, 4))
            y += 0.3
        if hoops:
            y = y0 + 3.0
            while y < y1 + 0.9:
                put("steel", 0.0, xf(torus(0.42, 0.025, 10, 3), (0, y, 0.35)))
                y += 1.2


def kdome(cy, r, n=8, x=0.0, z=0.0):
    """colliders for a sphere's upper half (centre at cy, radius r): n slices, each as wide as the sphere at its top"""
    for i in range(n):
        y0, y1 = r * i / n, r * (i + 1) / n
        kcyl(x, z, math.sqrt(max(r * r - y1 * y1, 0.04)) if i < n - 1 else r * 0.3, cy + y0, cy + y1)


def rail_loop(pts, y, slot="alu"):
    """a handrail round a closed outline [(x, z)] at deck height y"""
    rail(slot, [(x, y, z) for x, z in pts + pts[:1]], h=1.1, r=0.05, every=2.0)


# =====================================================================================================================
# THE MINE

def bank(R=20.0, H=11.0):
    """the bank being mined: a regolith mound in two benches, rocks on it; a sloped collider under each facet of it"""
    prof = [(R, 0.0), (R * 0.8, H * 0.32), (R * 0.68, H * 0.36), (R * 0.5, H * 0.68), (R * 0.36, H * 0.72),
            (R * 0.14, H * 0.96), (0.0, H)]
    N = 28
    put("ore", 0.12, lathe(prof, N))
    for i, (r, y, s) in enumerate(((R * 0.74, H * 0.36, 1.1), (R * 0.71, H * 0.36, 0.7), (R * 0.42, H * 0.72, 0.9),
                                    (R * 0.9, H * 0.12, 1.3), (R * 0.86, H * 0.2, 0.8), (R * 0.6, H * 0.5, 1.0),
                                    (R * 0.3, H * 0.83, 0.8), (R * 0.95, H * 0.06, 0.9))):
        a = 0.7 + i * 2.1
        put("rock", 0.04, ball(math.cos(a) * r, y + s * 0.2, math.sin(a) * r, s, 5, 4, (1.0, 0.7, 1.2)))

    c, s = math.cos(PI / N), math.sin(PI / N)
    for i in range(N):
        with at(0, 0, TAU * (i + 0.5) / N):
            for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
                kslope(-r0 * s, r0 * s, r1 * c, y1, r0 * c, y0, 1.2)


def excavator():
    """the bucket-wheel excavator, its boom toward +z: crawlers, the turntable, the machine house with its cab, the
    counterweight boom toward -z, the A-frame and the stays, the main boom with its belt and the bucket wheel turning at its
    tip (a `wheel` mark, its axle the frame's x), the discharge boom toward -x (its chute's mouth at (-11.5, 3.9, -1.5))"""
    for sx in (-1, 1):                                                           # crawlers
        x = sx * 3.4
        put("tire", 0.06, bx(x - 1.3, 0.3, -5.2, x + 1.3, 2.1, 5.2))
        for z in (-5.2, 5.2):
            put("tire", 0.04, cyl(x, 1.2, z, 0.9, 2.6, 14, rot=(0, 0, PI / 2)))
        for i in range(5):
            put("steel", 0.0, cyl(x + sx * 1.31, 1.2, -4.0 + i * 2.0, 0.55, 0.04, 10, rot=(0, 0, PI / 2)))
        for i in range(-9, 10):
            put("dark", 0.0, bx(x - 1.31, 2.1, i * 0.55 - 0.12, x + 1.31, 2.13, i * 0.55 + 0.12))
        kbox(x - 1.3, 0, -6.1, x + 1.3, 2.1, 6.1)
    put("steel", 0.05, bx(-2.1, 1.0, -3.0, 2.1, 2.4, 3.0))
    put("dark", 0.05, cyl(0, 2.7, 0, 4.0, 0.6, 24))
    # the house: yellow, a cyan band, louvres, a door and a ladder up to the roof's rail
    put("hazard", 0.08, bx(-3.0, 3.0, -5.5, 3.0, 8.0, 2.0))
    put("cyan", 0.0, bx(-3.01, 6.6, -5.51, 3.01, 7.0, 2.01))
    for z in (-4.4, -2.8, -1.2):
        put("dark", 0.0, bx(3.0, 4.0, z - 0.6, 3.01, 5.6, z + 0.6))
    put("dark", 0.0, bx(-3.01, 3.0, -4.6, -3.0, 5.2, -3.6))
    put("lamp", 0.0, bx(-3.12, 5.4, -4.4, -3.0, 5.5, -3.8))
    cage_ladder(-3.25, -2.4, 3.0, 8.0, -PI / 2, hoops=False)
    rail("alu", [(-2.9, 8.0, -5.4), (2.9, 8.0, -5.4), (2.9, 8.0, -3.2)], h=1.0, r=0.04, every=1.6)
    kbox(-3.0, 2.4, -5.5, 3.0, 8.0, 2.0)
    # the cab, on the boom's right
    put("cream", 0.04, bx(1.4, 8.0, -0.4, 3.4, 10.4, 2.2))
    put("pane", 0.0, bx(1.6, 8.9, 2.2, 3.2, 10.0, 2.21))
    put("pane", 0.0, bx(3.4, 8.9, 0.0, 3.41, 10.0, 1.9))
    put("cyan", 0.02, bx(1.3, 10.4, -0.5, 3.5, 10.7, 2.3))
    kbox(1.4, 8.0, -0.4, 3.4, 10.7, 2.2)
    # the counterweight boom and its block
    for sx in (-1, 1):
        put("hazard", 0.03, strut((sx * 1.1, 7.6, -5.4), (sx * 0.9, 7.2, -14.5), 0.2, 6))
        put("hazard", 0.03, strut((sx * 1.1, 5.0, -5.4), (sx * 0.9, 6.0, -14.5), 0.16, 6))
        for k in range(4):
            z0, z1 = -6.0 - k * 2.1, -8.1 - k * 2.1
            put("hazard", 0.0, strut((sx * 1.05, 5.1 + (k + 0.3) * 0.25, z0), (sx * 1.0, 7.5 - (k + 1) * 0.1, z1), 0.07, 4))
    put("hazard", 0.06, bx(-1.7, 5.0, -17.4, 1.7, 7.9, -14.2))
    for i in range(5):
        z = -17.4 + 0.3 + i * 0.62
        for sx in (-1, 1):
            put("dark", 0.0, bx(sx * 1.7 - (0.005 if sx < 0 else 0), 5.2, z, sx * 1.7 + (0.005 if sx > 0 else 0), 7.7, z + 0.3))
    put("cyan", 0.0, bx(-1.71, 7.5, -17.41, 1.71, 7.9, -14.19))
    kbox(-1.7, 5.0, -17.4, 1.7, 7.9, -14.2)
    # the A-frame and the stays
    top = (0.0, 16.5, -1.6)
    for sx in (-1, 1):
        put("hazard", 0.03, strut((sx * 2.0, 8.0, -1.0), top, 0.18, 6))
        put("hazard", 0.03, strut((sx * 2.0, 8.0, -3.6), top, 0.14, 6))
        put("dark", 0.0, strut(top, (sx * 0.9, 7.05, 18.6), 0.05, 4))
        put("dark", 0.0, strut(top, (sx * 0.6, 7.6, -14.4), 0.05, 4))
    put("hazard", 0.02, cyl(0, 16.5, -1.6, 0.35, 1.4, 8, rot=(0, 0, PI / 2)))
    # the main boom: four chords, verticals and diagonals each side, its belt, a walkway on its left
    lo0, lo1, up0, up1 = 4.0, 5.4, 7.4, 7.0
    Z0, Z1 = 2.0, 18.8
    for sx in (-1, 1):
        put("hazard", 0.03, strut((sx * 1.1, lo0, Z0), (sx * 1.1, lo1, Z1), 0.16, 6))
        put("hazard", 0.03, strut((sx * 0.9, up0, Z0), (sx * 0.9, up1, Z1), 0.14, 6))
        n = 7
        for k in range(n + 1):
            f = k / n
            z = Z0 + (Z1 - Z0) * f
            yl, yu = lo0 + (lo1 - lo0) * f, up0 + (up1 - up0) * f
            put("hazard", 0.0, strut((sx * 1.05, yl, z), (sx * 0.92, yu, z), 0.07, 4))
            if k < n:
                f2 = (k + 1) / n
                put("hazard", 0.0, strut((sx * 1.05, yl, z), (sx * 0.92, up0 + (up1 - up0) * f2, Z0 + (Z1 - Z0) * f2), 0.06, 4))
    put("dark", 0.0, slab3((0, lo0 + 0.5, Z0), (0, lo1 + 0.5, Z1), 1.4, 0.2))
    put("alu", 0.0, slab3((0, lo0 + 0.1, Z0), (0, lo1 + 0.1, Z1), 0.7, 0.08, off=1.6))
    kslope(-1.2, 1.2, Z0, lo0 + 0.5, Z1, lo1 + 0.5, 0.8)
    # the wheel's hub on the boom's tip, the wheel on its left
    put("hazard", 0.04, bx(-1.3, 4.8, 18.4, 1.3, 7.4, 19.8))
    put("steel", 0.03, cyl(-1.6, 5.8, 19.6, 0.45, 1.4, 10, rot=(0, 0, PI / 2)))
    with at(-2.9, 19.6, 0, 5.8):
        with moving("wheel", speed=0.7):
            put("hazard", 0.05, xf(torus(4.6, 0.32, 28, 6), (0, 0, 0), (0, 0, PI / 2)))
            put("cyan", 0.03, xf(torus(2.0, 0.22, 18, 5), (0, 0, 0), (0, 0, PI / 2)))
            put("dark", 0.03, cyl(0, 0, 0, 0.7, 1.8, 12, rot=(0, 0, PI / 2)))
            for i in range(10):
                a = TAU * i / 10
                c, s = math.cos(a), math.sin(a)
                put("hazard", 0.0, strut((0, s * 0.7, c * 0.7), (0, s * 4.4, c * 4.4), 0.15, 5))
                with at(0, 0, 0):
                    put("dark", 0.04, xf(bx(-0.75, -0.55, -0.7, 0.75, 0.55, 0.7), (0, s * 5.1, c * 5.1), (-a, 0, 0)))
                    put("steel", 0.0, xf(bx(-0.7, 0.55, 0.5, 0.7, 0.75, 0.9), (0, s * 5.1, c * 5.1), (-a, 0, 0)))
    # the discharge boom toward -x, its belt and the chute
    for sz in (-1, 1):
        put("hazard", 0.03, strut((-3.0, 6.6, -1.5 + sz * 0.7), (-11.0, 5.4, -1.5 + sz * 0.7), 0.13, 6))
        put("hazard", 0.03, strut((-3.0, 4.4, -1.5 + sz * 0.7), (-10.9, 5.3, -1.5 + sz * 0.7), 0.1, 6))
    put("dark", 0.0, slab3((-3.0, 6.9, -1.5), (-11.0, 5.7, -1.5), 1.1, 0.15))
    put("dark", 0.03, frustum(rect(-12.1, -2.2, -10.7, -0.8), rect(-11.8, -1.9, -11.2, -1.1), 5.4, 3.9))


def conveyor(pts, w=2.2, skip_end=False):
    """the ore conveyor along site points [(x, y, z)] (y the belt's top): a steel deck girder with the dark belt on it, a
    walkway with its rail on the +x side, trusses under it, A-frame trestles every 9 m down to the ground; a `belt` mark
    with the path for the game's ore lumps. skip_end: no trestle under the last point (the belt's head rests on a hopper)"""
    P = [Vector(p) for p in pts]
    for si, (a, b) in enumerate(zip(P, P[1:])):
        d = b - a
        L = Vector((d.x, 0, d.z)).length
        side = Vector((d.z, 0, -d.x)).normalized()
        put("steel", 0.03, slab3(a - Vector((0, 0.12, 0)), b - Vector((0, 0.12, 0)), w, 0.6))
        put("dark", 0.0, slab3(a + Vector((0, 0.02, 0)), b + Vector((0, 0.02, 0)), 1.3, 0.16))
        put("alu", 0.0, slab3(a - Vector((0, 0.3, 0)), b - Vector((0, 0.3, 0)), 0.8, 0.08, off=w / 2 + 0.4))
        ra, rb = a + side * (w / 2 + 0.78) - Vector((0, 0.3, 0)), b + side * (w / 2 + 0.78) - Vector((0, 0.3, 0))
        put("alu", 0.0, strut(tuple(ra + Vector((0, 1.0, 0))), tuple(rb + Vector((0, 1.0, 0))), 0.04, 4))
        for s in (-1, 1):
            ca, cb = a + side * s * (w / 2 - 0.15) - Vector((0, 1.9, 0)), b + side * s * (w / 2 - 0.15) - Vector((0, 1.9, 0))
            put("steel", 0.0, strut(tuple(ca), tuple(cb), 0.08, 4))
        n = max(1, round(L / 9.0))
        for k in range(n + 1):
            f = k / n
            p = a + d * f
            for s in (-1, 1):
                q = p + side * s * (w / 2 - 0.15)
                put("steel", 0.0, strut(tuple(q - Vector((0, 0.72, 0))), tuple(q - Vector((0, 1.9, 0))), 0.06, 4))
            if not (skip_end and si == len(P) - 2 and k == n):
                yt = p.y - 0.72
                if yt > 2.4:
                    for s in (-1, 1):
                        foot = p + side * s * (w / 2 + 0.5)
                        put("steel", 0.02, strut((foot.x, 0.0, foot.z), tuple(p + side * s * (w / 2 - 0.3) - Vector((0, 0.72, 0))), 0.14, 6))
                        put("concrete", 0.02, cyl(foot.x, 0.15, foot.z, 0.45, 0.3, 8))
                        kcyl(foot.x, foot.z, 0.18, 0, yt)
                    l, r_ = p + side * (w / 2 + 0.2), p - side * (w / 2 + 0.2)
                    put("steel", 0.0, strut((l.x, yt * 0.5, l.z), (r_.x, yt * 0.5, r_.z), 0.06, 4))
        with at(a.x, a.z, math.atan2(d.x, d.z)):
            kslope(-w / 2, w / 2, 0.0, a.y, L, b.y, 0.8)
    if BUILD[0]:
        with at(0, 0):
            mark("belt", 0.0, pts=";".join(f"{p.x:.2f},{p.y + 0.18:.2f},{p.z:.2f}" for p in P))


def crusher(h=14.0):
    """the crusher house the conveyor climbs to: a cream tower h tall with a cyan band, its hopper on the roof (its mouth
    at h + 2.8, where the belt's head comes in), a stair tower on its -z side, a gallery toward +x into the refinery"""
    put("concrete", 0.04, bx(-5.0, 0, -5.0, 5.0, 0.4, 5.0))
    put("cream", 0.1, bx(-4.5, 0.4, -4.5, 4.5, h, 4.5))
    put("cyan", 0.0, bx(-4.51, h - 1.8, -4.51, 4.51, h - 1.2, 4.51))
    put("gold", 0.0, bx(-4.515, h - 1.15, -4.515, 4.515, h - 1.05, 4.515))
    y = 3.0
    while y + 1.2 < h - 2.2:
        for s in (-1, 1):
            put("pane", 0.0, bx(-3.0, y, s * 4.5 - (0.005 if s < 0 else 0), 3.0, y + 1.2, s * 4.5 + (0.005 if s > 0 else 0)))
        y += 3.6
    put("panel", 0.03, bx(-2.0, 0.4, 4.4, 2.0, 4.6, 4.65))
    for j in range(1, 6):
        put("dark", 0.0, bx(-2.0, 0.4 + j * 0.7, 4.65, 2.0, 0.48 + j * 0.7, 4.66))
    put("hazard", 0.0, bx(-2.1, 4.6, 4.5, 2.1, 4.9, 4.7))
    kbox(-5.0, 0, -5.0, 5.0, h, 5.0)
    put("dark", 0.06, frustum(rect(-2.4, -2.4, 2.4, 2.4), rect(-3.8, -3.8, 3.8, 3.8), h, h + 2.8))
    put("hazard", 0.0, frustum(rect(-3.82, -3.82, 3.82, 3.82), rect(-3.85, -3.85, 3.85, 3.85), h + 2.5, h + 2.8))
    kbox(-3.8, h, -3.8, 3.8, h + 2.8, 3.8)
    rail_loop(rect(-4.3, -4.3, 4.3, 4.3), h)
    # the stair tower on -z: a cage of steel, landings, flights
    with at(0, -6.6, PI / 2):
        for x, z in ((-1.6, -2.0), (1.6, -2.0), (1.6, 2.0), (-1.6, 2.0)):
            put("steel", 0.02, bx(x - 0.12, 0, z - 0.12, x + 0.12, h, z + 0.12))
        nl = max(2, round(h / 3.5))
        rise = h / nl
        for k in range(nl):
            y = rise * (k + 1)
            put("alu", 0.02, bx(-1.5, y - 0.12, -1.9, 1.5, y, 1.9))
            z0, z1 = (-2.0, 1.0) if k % 2 == 0 else (1.0, -2.0)
            for i in range(10):
                f = i / 10
                put("alu", 0.0, bx(-1.4, y - rise + rise * f - 0.1, z0 + (z1 - z0) * f - 0.15, 0.0 if k % 2 == 0 else -0.1,
                                   y - rise + rise * f, z0 + (z1 - z0) * f + 0.15))
            xs = (-1.45, 0.05) if k % 2 == 0 else (-1.45, -0.05)
            for xx in xs:
                put("steel", 0.0, strut((xx, y - rise, z0), (xx, y, z1), 0.06, 4))
            rail("alu", [(-1.6, y, 2.0), (-1.6, y, -2.0), (1.6, y, -2.0)], h=1.0, r=0.035, every=1.4)
        kbox(-1.7, 0, -2.1, 1.7, h, 2.1)
    # the gallery into the refinery: a cream box on a steel bent, windows down its side
    put("cream", 0.05, bx(4.5, 5.6, -1.4, 10.0, 8.0, 1.4))
    put("cyan", 0.0, bx(4.5, 8.0, -1.45, 10.0, 8.25, 1.45))
    for x in (6.0, 8.4):
        for s in (-1, 1):
            put("pane", 0.0, bx(x - 0.5, 6.4, s * 1.4 - (0.005 if s < 0 else 0), x + 0.5, 7.2, s * 1.4 + (0.005 if s > 0 else 0)))
    for s in (-1, 1):
        put("steel", 0.02, bx(7.4, 0, s * 1.2 - 0.15, 7.7, 5.6, s * 1.2 + 0.15))
    kbox(4.5, 5.6, -1.4, 10.0, 8.25, 1.4)
    kbox(7.3, 0, -1.4, 7.8, 5.6, 1.4)


def refinery(L=40.0, D=18.0, H=12.0, name="HE-3 REFINERY"):
    """the refinery hall, L along x, D deep, its front toward +z: cream panelled walls, a high ribbon of glass, the cyan
    band and gold line under the eaves, two roller doors under the name, an aluminium roof with four fan housings and a
    ridge vent, pipe stubs on its +x end"""
    put("concrete", 0.06, bx(-L / 2 - 0.6, 0, -D / 2 - 0.6, L / 2 + 0.6, 0.4, D / 2 + 0.6))
    put("cream", 0.14, bx(-L / 2, 0.4, -D / 2, L / 2, H, D / 2))
    kbox(-L / 2 - 0.6, 0, -D / 2 - 0.6, L / 2 + 0.6, H, D / 2 + 0.6)
    for i in range(1, 10):
        x = -L / 2 + L * i / 10
        for z in (-D / 2 - 0.006, D / 2):
            put("stone2", 0.0, bx(x - 0.2, 0.4, z, x + 0.2, H, z + 0.006))
    for z, s in ((D / 2, 1), (-D / 2, -1)):
        put("pane", 0.0, bx(-L / 2 + 1.0, H - 3.6, z - (0.004 if s < 0 else 0), L / 2 - 1.0, H - 2.4, z + (0.004 if s > 0 else 0)))
    band(rect(-L / 2, -D / 2, L / 2, D / 2), rect(-L / 2, -D / 2, L / 2, D / 2), H - 1.6, H - 0.8, "cyan", t=0.01)
    band(rect(-L / 2, -D / 2, L / 2, D / 2), rect(-L / 2, -D / 2, L / 2, D / 2), H - 0.7, H - 0.55, "gold", t=0.012)
    put("alu", 0.08, xf(extrude([(-D / 2 - 0.4, 0.0), (D / 2 + 0.4, 0.0), (D / 2 + 0.4, 0.4), (0.0, 1.6), (-D / 2 - 0.4, 0.4)], L + 0.8, "x"), (0, H, 0)))
    kbox(-L / 2, H, -D / 2, L / 2, H + 1.6, D / 2)
    put("light", 0.04, bx(-L / 2 + 2, H + 1.6, -0.8, L / 2 - 2, H + 2.4, 0.8))
    kbox(-L / 2 + 2, H + 1.6, -0.8, L / 2 - 2, H + 2.4, 0.8)
    for x in (-L * 0.3, -L * 0.1, L * 0.1, L * 0.3):
        for z in (-D * 0.25,):
            put("light", 0.04, cyl(x, H + 1.5, z, 1.3, 1.6, 14))
            put("dark", 0.0, cyl(x, H + 2.31, z, 1.05, 0.02, 14))
            kcyl(x, z, 1.3, H + 0.7, H + 2.3)
    for x in (-L * 0.25, L * 0.12):                                                 # roller doors
        put("panel", 0.03, bx(x - 3.2, 0.4, D / 2 - 0.1, x + 3.2, 6.4, D / 2 + 0.15))
        for j in range(1, 8):
            put("dark", 0.0, bx(x - 3.2, 0.4 + j * 0.75, D / 2 + 0.15, x + 3.2, 0.48 + j * 0.75, D / 2 + 0.16))
        put("hazard", 0.02, bx(x - 3.5, 6.4, D / 2, x + 3.5, 6.8, D / 2 + 0.3))
        for sx in (-1, 1):
            put("hazard", 0.0, bx(x + sx * 3.2 - 0.15, 0.4, D / 2, x + sx * 3.2 + 0.15, 6.4, D / 2 + 0.25))
        put("dark", 0.02, bx(x - 0.4, 7.0, D / 2, x + 0.4, 7.4, D / 2 + 0.4))
        put("lamp", 0.0, bx(x - 0.32, 6.95, D / 2 + 0.05, x + 0.32, 7.0, D / 2 + 0.35))
    put("board", 0.02, bx(-L * 0.1 - 6.0, 7.4, D / 2, -L * 0.1 + 6.0, 8.9, D / 2 + 0.12))
    with at(-L * 0.1, 0):
        sign(name, 7.55, D / 2 + 0.13, 11.4, 1.2)
    for k, y in enumerate((3.0, 4.4, 5.8)):                                         # pipe stubs on +x
        put(("cyan", "cream", "alu")[k], 0.02, cyl(L / 2 + 0.8, y, -D * 0.2 + k * 1.2, 0.35, 1.6, 10, rot=(0, 0, PI / 2)))
        put("steel", 0.0, cyl(L / 2 + 0.05, y, -D * 0.2 + k * 1.2, 0.55, 0.1, 10, rot=(0, 0, PI / 2)))


def stack(h, r):
    """an exhaust stack, h tall, r at its foot: cream, tapering, two cyan bands, a gold ring, a dark cap, a ladder up its
    +z side to a railed platform near the top, the red lamp"""
    put("concrete", 0.04, cyl(0, 0.2, 0, r * 1.5, 0.4, 16))
    put("cream", 0.08, cyl(0, h / 2, 0, r, h, 18, rt=r * 0.78))
    for f in (0.64, 0.8):
        rr = r * (1 - 0.22 * f) + 0.02
        put("cyan", 0.0, cyl(0, h * f, 0, rr, h * 0.05, 18, rt=rr - r * 0.22 * 0.05))
    put("gold", 0.0, cyl(0, h * 0.72, 0, r * (1 - 0.22 * 0.72) + 0.025, 0.15, 18))
    put("dark", 0.03, cyl(0, h - 0.3, 0, r * 0.8, 0.6, 18, rt=r * 0.82))
    yp = h - 3.0
    rp = r * (1 - 0.22 * yp / h)
    put("alu", 0.02, sector([(rp - 0.02, yp - 0.12), (rp + 1.0, yp - 0.12), (rp + 1.0, yp), (rp - 0.02, yp)], 0, TAU, 18))
    put("alu", 0.0, xf(torus(rp + 0.95, 0.04, 18, 3), (0, yp + 1.05, 0)))
    for i in range(6):
        a = TAU * i / 6
        put("alu", 0.0, strut((math.cos(a) * (rp + 0.95), yp, math.sin(a) * (rp + 0.95)), (math.cos(a) * (rp + 0.95), yp + 1.05, math.sin(a) * (rp + 0.95)), 0.035, 4))
    cage_ladder(0, r + 0.25, 0.4, yp, 0)
    kcyl(0, 0, r, 0, h)
    with at(0, 0):
        blinker(h + 0.5, 0.35)


def cold_boxes(n=3, h=17.0, r=1.5, gap=4.2):
    """the cold boxes where the helium is separated: n cream columns in a row along x on a plinth, cyan bands, dark domes,
    a railed platform joining them at 12 m with a ladder, the lines between their tops"""
    L = (n - 1) * gap
    put("concrete", 0.05, bx(-L / 2 - 2.4, 0, -2.4, L / 2 + 2.4, 0.5, 2.4))
    kbox(-L / 2 - 2.4, 0, -2.4, L / 2 + 2.4, 0.5, 2.4)
    for i in range(n):
        x = -L / 2 + i * gap
        put("cream", 0.08, cyl(x, 0.5 + h / 2, 0, r, h, 16))
        put("dark", 0.04, ball(x, 0.5 + h, 0, r, 16, 5, (1, 0.45, 1)))
        for y in (4.0, h - 2.0):
            put("cyan", 0.0, cyl(x, y, 0, r + 0.02, 0.6, 16))
        put("he3", 0.0, cyl(x, h * 0.5, 0, r + 0.025, 0.25, 16))
        put("steel", 0.02, cyl(x, 0.5 + h + r * 0.45 + 0.3, 0, 0.25, 0.6, 8))
        kcyl(x, 0, r, 0.5, 0.5 + h + r * 0.45)
    if n > 1:
        put("alu", 0.0, strut((-L / 2, 0.5 + h + r * 0.45 + 0.6, 0), (L / 2, 0.5 + h + r * 0.45 + 0.6, 0), 0.22, 8))
    yp = 12.0
    put("alu", 0.02, bx(-L / 2 - 1.0, yp - 0.15, r + 0.05, L / 2 + 1.0, yp, r + 1.3))
    kbox(-L / 2 - 1.0, yp - 0.15, r + 0.05, L / 2 + 1.0, yp, r + 1.3)
    rail("alu", [(-L / 2 - 1.0, yp, r + 0.05), (-L / 2 - 1.0, yp, r + 1.3), (L / 2 + 1.0, yp, r + 1.3), (L / 2 + 1.0, yp, r + 0.05)], h=1.1, r=0.04, every=1.6)
    for x in (-L / 2 - 0.9, L / 2 + 0.9):
        put("steel", 0.0, strut((x, 0.5, r + 1.25), (x, yp - 0.15, r + 1.25), 0.07, 4))
    cage_ladder(L / 2 + 1.6, r + 0.7, 0.5, yp, PI / 2)


def radiator(L=16.0, h=8.0):
    """a heat radiator: a thin white panel L long standing edge-on to the sun, ribbed both sides, on a steel frame of three
    portal posts, its manifold along the foot in cyan and the header along the top"""
    put("concrete", 0.03, bx(-L / 2 - 0.6, 0, -1.2, L / 2 + 0.6, 0.3, 1.2))
    for x in (-L / 2, 0.0, L / 2):
        for z in (-0.8, 0.8):
            put("steel", 0.02, bx(x - 0.15, 0.3, z - 0.15, x + 0.15, h + 0.6, z + 0.15))
        put("steel", 0.02, bx(x - 0.15, h + 0.6, -0.95, x + 0.15, h + 0.9, 0.95))
    put("alu", 0.04, bx(-L / 2 + 0.2, 1.4, -0.1, L / 2 - 0.2, h, 0.1))
    for i in range(1, int(L * 1.5)):
        x = -L / 2 + 0.2 + i * (L - 0.4) / int(L * 1.5)
        for s in (-1, 1):
            put("steel", 0.0, bx(x - 0.04, 1.6, s * 0.1 - (0.005 if s < 0 else 0), x + 0.04, h - 0.2, s * 0.1 + (0.005 if s > 0 else 0)))
    put("cyan", 0.03, cyl(0, 1.1, 0, 0.35, L - 0.4, 10, rot=(0, 0, PI / 2)))
    for x in (-L / 2 + 0.4, 0.0, L / 2 - 0.4):
        put("steel", 0.0, bx(x - 0.12, 0.3, -0.12, x + 0.12, 0.8, 0.12))
    put("alu", 0.02, cyl(0, h + 0.25, 0, 0.25, L - 0.4, 10, rot=(0, 0, PI / 2)))
    kbox(-L / 2 - 0.2, 0.3, -1.0, L / 2 + 0.2, h + 0.9, 1.0)


def derrick():
    """the drilling derrick: a concrete pad, the substructure up to the drill floor at 7.6 m, a cream lattice tower to the
    crown house at 46 m (the red lamp on it), the racking board, the doghouse and the drawworks on the floor, the stair
    and the catwalk up to it, a pipe rack; the drill string pumping and turning (a `drill` mark)"""
    put("concrete", 0.08, bx(-8, 0, -8, 8, 1.0, 8))
    kbox(-8, 0, -8, 8, 1.0, 8)
    for sx in (-1, 1):
        for sz in (-1, 1):
            put("steel", 0.04, bx(sx * 5.4 - 0.4, 1.0, sz * 5.4 - 0.4, sx * 5.4 + 0.4, 7.0, sz * 5.4 + 0.4))
        put("steel", 0.0, strut((sx * 5.4, 1.4, -5.0), (sx * 5.4, 6.6, 5.0), 0.12, 4))
        put("steel", 0.0, strut((-5.0, 1.4, sx * 5.4), (5.0, 6.6, sx * 5.4), 0.12, 4))
    put("dark", 0.06, bx(-6.5, 7.0, -6.5, 6.5, 7.6, 6.5))
    kbox(-6.5, 1.0, -6.5, 6.5, 7.6, 6.5)
    put("dark", 0.03, cyl(0, 7.75, 0, 1.4, 0.3, 16))
    # the tower: four legs from the floor's corners to the crown, girts and crossed braces on each face
    b0, b1, y0, y1 = 5.0, 1.7, 7.6, 46.0
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for sx, sz in corners:
        put("cream", 0.03, strut((sx * b0, y0, sz * b0), (sx * b1, y1, sz * b1), 0.22, 6))
    nb = 9
    hw = lambda y: b0 + (b1 - b0) * (y - y0) / (y1 - y0)
    for k in range(nb + 1):
        y = y0 + (y1 - y0) * k / nb
        for i in range(4):
            (ax, az), (bx_, bz) = corners[i], corners[(i + 1) % 4]
            w = hw(y)
            put("alu", 0.0, strut((ax * w, y, az * w), (bx_ * w, y, bz * w), 0.09, 4))
            if k < nb:
                y2 = y0 + (y1 - y0) * (k + 1) / nb
                w2 = hw(y2)
                put("alu", 0.0, strut((ax * w, y, az * w), (bx_ * w2, y2, bz * w2), 0.06, 4))
                put("alu", 0.0, strut((bx_ * w, y, bz * w), (ax * w2, y2, az * w2), 0.06, 4))
    put("cyan", 0.06, bx(-2.2, y1, -2.2, 2.2, y1 + 2.6, 2.2))
    put("gold", 0.0, bx(-2.21, y1 + 2.0, -2.21, 2.21, y1 + 2.12, 2.21))
    for s in (-1, 1):
        put("steel", 0.02, cyl(s * 0.8, y1 + 1.3, 2.4, 0.5, 0.4, 12, rot=(PI / 2, 0, 0)))  # sheaves
    kbox(-2.2, y1, -2.2, 2.2, y1 + 2.6, 2.2)
    with at(0, 0):
        blinker(y1 + 3.1, 0.5)
    # the racking board at 30 m
    yb = 30.0
    wb = hw(yb)
    put("alu", 0.02, bx(-wb - 1.2, yb - 0.15, wb - 0.3, wb + 1.2, yb, wb + 1.4))
    rail("alu", [(-wb - 1.2, yb, wb + 1.4), (wb + 1.2, yb, wb + 1.4)], h=1.0, r=0.035, every=1.5)
    cage_ladder(wb + 0.9, -wb - 0.4, y0, yb, PI / 2)
    # the doghouse and the drawworks on the floor
    put("cream", 0.05, bx(-6.4, 7.6, -6.4, -2.6, 10.6, -2.8))
    put("pane", 0.0, bx(-6.0, 8.8, -2.8, -3.0, 10.0, -2.79))
    put("cyan", 0.02, bx(-6.5, 10.6, -6.5, -2.5, 10.9, -2.7))
    kbox(-6.4, 7.6, -6.4, -2.6, 10.9, -2.8)
    put("hazard", 0.05, bx(2.4, 7.6, -6.2, 6.2, 10.0, -3.2))
    put("dark", 0.03, cyl(4.3, 9.2, -4.7, 0.9, 3.4, 12, rot=(0, 0, PI / 2)))
    kbox(2.4, 7.6, -6.2, 6.2, 10.0, -3.2)
    rail("alu", [(-6.5, 7.6, 6.4), (-6.5, 7.6, -2.6)], h=1.1, r=0.04, every=1.6)
    rail("alu", [(6.5, 7.6, -3.0), (6.5, 7.6, 6.5), (2.2, 7.6, 6.5)], h=1.1, r=0.04, every=1.6)
    # the stair up the -x side to the floor
    for i in range(16):
        f = i / 16
        put("alu", 0.0, bx(-9.2, 1.0 + 6.6 * f - 0.12, 6.0 - 10.0 * f - 0.36, -7.6, 1.0 + 6.6 * f, 6.0 - 10.0 * f + 0.0))
    for x in (-9.2, -7.6):
        put("steel", 0.0, strut((x, 0.0, 7.4), (x, 7.54, -4.0), 0.06, 4))
        put("steel", 0.0, strut((x, 0.0, -4.0), (x, 7.4, -4.0), 0.08, 4))
    rail("alu", [(-9.25, 0.0, 7.4), (-9.25, 7.6, -4.4)], h=1.0, r=0.035, every=2.0)
    put("alu", 0.02, bx(-9.4, 7.4, -5.4, -6.5, 7.6, -3.6))                                  # its landing onto the floor
    put("steel", 0.0, bx(-9.3, 0.0, -5.3, -9.1, 7.4, -5.1))
    kbox(-9.4, 1.0, -5.4, -6.5, 7.6, -3.6)
    kslope(-9.2, -7.6, -4.2, 7.6, 6.4, 1.0, 0.5)
    # the catwalk (v-door ramp) from the pipe rack on +z up to the floor, and the pipe rack
    put("steel", 0.03, slab3((0, 1.0, 16.0), (0, 7.6, 6.5), 2.4, 0.4))
    kslope(-1.2, 1.2, 6.5, 7.6, 16.0, 1.0, 0.6)
    for sx in (-1, 1):
        put("steel", 0.02, bx(sx * 3.0 - 0.15, 0, 9.0, sx * 3.0 + 0.15, 1.6, 9.3))
        put("steel", 0.02, bx(sx * 3.0 - 0.15, 0, 14.0, sx * 3.0 + 0.15, 1.6, 14.3))
    for z in (9.0, 14.0):
        put("steel", 0.0, bx(-3.4, 1.6, z, 3.4, 1.8, z + 0.3))
    for i in range(7):
        put(("cyan" if i % 3 == 0 else "steel"), 0.0, cyl(-2.4 + i * 0.8, 2.1, 11.6, 0.32, 9.0, 8, rot=(PI / 2, 0, 0)))
    kbox(-3.4, 0, 8.8, 3.4, 2.5, 14.5)
    # the drill string: the kelly, the top drive and its yellow frame (the game pumps it 9 m and turns it)
    with at(0, 0, 0, 7.6):
        with moving("drill", travel=9.0):
            put("steel", 0.03, cyl(0, 3.0, 0, 0.45, 22.0, 10))
            put("hazard", 0.05, bx(-1.2, 14.0, -1.2, 1.2, 17.2, 1.2))
            put("dark", 0.03, cyl(0, 17.6, 0, 0.9, 0.8, 10))
            for s in (-1, 1):
                put("hazard", 0.0, bx(s * 1.3 - 0.15, 13.8, -0.15, s * 1.3 + 0.15, 17.0, 0.15))


def horton(r=6.5, band_slot="cyan"):
    """a Horton sphere for the He-3: cream on eight legs with crossed braces, a cyan band and a lit band round its
    shoulder, a railed walk round its equator, a manway and a railed top; a caged ladder up to the walk"""
    cy = r + 3.4
    put("concrete", 0.05, cyl(0, 0.2, 0, r + 1.6, 0.4, 24))
    n = 8
    for i in range(n):
        a = TAU * i / n
        c, s = math.cos(a), math.sin(a)
        put("steel", 0.04, strut((c * r, 0.4, s * r), (c * r, cy, s * r), 0.24, 6))
        a2 = TAU * (i + 1) / n
        put("steel", 0.0, strut((c * r, 0.9, s * r), (math.cos(a2) * r, cy - 3.6, math.sin(a2) * r), 0.08, 4))
        put("steel", 0.0, strut((math.cos(a2) * r, 0.9, math.sin(a2) * r), (c * r, cy - 3.6, s * r), 0.08, 4))
    put("cream", 0.12, ball(0, cy, 0, r, 28, 16))
    lat = 0.62
    rb = r * math.cos(lat)
    put(band_slot, 0.0, sector([(rb - 0.05, cy + r * math.sin(lat) - 0.35), (rb + 0.03, cy + r * math.sin(lat) - 0.35),
                                (rb * 0.97 + 0.03, cy + r * math.sin(lat) + 0.35), (rb * 0.97 - 0.05, cy + r * math.sin(lat) + 0.35)], 0, TAU, 28))
    lat2 = 0.3
    rb2 = r * math.cos(lat2)
    put("he3", 0.0, sector([(rb2 - 0.05, cy + r * math.sin(lat2) - 0.15), (rb2 + 0.025, cy + r * math.sin(lat2) - 0.15),
                            (rb2 * 0.995 + 0.025, cy + r * math.sin(lat2) + 0.15), (rb2 * 0.995 - 0.05, cy + r * math.sin(lat2) + 0.15)], 0, TAU, 28))
    put("alu", 0.02, sector([(r - 0.05, cy - 0.15), (r + 1.0, cy - 0.15), (r + 1.0, cy), (r - 0.05, cy)], 0, TAU, 28))
    put("alu", 0.0, xf(torus(r + 0.95, 0.045, 28, 3), (0, cy + 1.1, 0)))
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        put("alu", 0.0, strut((math.cos(a) * (r + 0.95), cy, math.sin(a) * (r + 0.95)), (math.cos(a) * (r + 0.95), cy + 1.1, math.sin(a) * (r + 0.95)), 0.035, 4))
    put("steel", 0.03, cyl(0, cy + r + 0.2, 0, 0.7, 0.8, 12))
    put("alu", 0.0, xf(torus(1.6, 0.04, 14, 3), (0, cy + r - 0.05, 0)))
    cage_ladder(0, r + 1.2, 0.4, cy, 0)
    kcyl(0, 0, r, 0.4, cy)
    kdome(cy, r)
    kcyl(0, 0, r + 1.0, cy - 0.15, cy)


def pipe_rack(pts, y=6.0, every=6.0, pipes=(("cream", 0.34), ("cyan", 0.28), ("alu", 0.24))):
    """a pipe rack along site points [(x, z)]: steel portal frames every 6 m, its pipes laid on the beams at y (mitred
    round the corners, a ball at each), each pipe's slot and radius in `pipes`"""
    P = [Vector((x, 0, z)) for x, z in pts]
    W = 1.9
    offs = [(-0.9 + 1.8 * i / max(1, len(pipes) - 1)) for i in range(len(pipes))]

    def side(a, b):
        d = b - a
        return Vector((d.z, 0, -d.x)).normalized()
    for (slot, r), o in zip(pipes, offs):
        line = []
        for i, p in enumerate(P):
            if i == 0:
                n = side(P[0], P[1])
            elif i == len(P) - 1:
                n = side(P[-2], P[-1])
            else:
                n1, n2 = side(P[i - 1], p), side(p, P[i + 1])
                n = (n1 + n2) / (1 + n1.dot(n2))
            q = p + n * o
            line.append((q.x, y + 0.2 + r, q.z))
        put(slot, 0.03, path_tube(line, r, 10))
        for q in line[1:-1]:
            put(slot, 0.0, ball(q[0], q[1], q[2], r * 1.15, 10, 7))
        for q in (line[0], line[-1]):
            put("steel", 0.0, ball(q[0], q[1], q[2], r * 1.2, 10, 7, (1, 1, 1)))
    for a, b in zip(P, P[1:]):
        d = b - a
        L = d.length
        n = side(a, b)
        k = max(1, round(L / every))
        for j in range(k + 1):
            if j == 0 and a is not P[0]:
                continue
            c = a + d * (j / k)
            for s in (-1, 1):
                f = c + n * s * W / 2
                put("steel", 0.02, bx(f.x - 0.16, 0, f.z - 0.16, f.x + 0.16, y + 0.2, f.z + 0.16))
                kbox(f.x - 0.16, 0, f.z - 0.16, f.x + 0.16, y + 0.2, f.z + 0.16)
            with at(c.x, c.z, math.atan2(n.x, n.z)):
                put("steel", 0.02, bx(-0.18, y - 0.25, -W / 2 - 0.3, 0.18, y + 0.2, W / 2 + 0.3))
        with at(a.x, a.z, math.atan2(d.x, d.z)):
            kbox(-W / 2 - 0.3, y - 0.25, 0, W / 2 + 0.3, y + 1.0, L)


def filling_shed(L=28.0, D=12.0, H=8.0):
    """the filling shed where canisters are charged: L along x, D deep, open toward +z in three bays lit inside, cream
    walls, a cyan band, an aluminium roof overhanging the front, the name on its fascia, charging posts in the bays"""
    put("concrete", 0.05, bx(-L / 2 - 0.5, 0, -D / 2 - 0.5, L / 2 + 0.5, 0.3, D / 2 + 3.5))
    kbox(-L / 2 - 0.5, 0, -D / 2 - 0.5, L / 2 + 0.5, 0.3, D / 2 + 3.5)
    put("cream", 0.1, bx(-L / 2, 0.3, -D / 2, L / 2, H, -D / 2 + 0.4))
    for sx in (-1, 1):
        put("cream", 0.08, bx(sx * L / 2 - (0.4 if sx > 0 else 0), 0.3, -D / 2, sx * L / 2 + (0.4 if sx < 0 else 0), H, D / 2))
        kbox(sx * L / 2 - 0.4, 0.3, -D / 2, sx * L / 2 + 0.4, H, D / 2)
    kbox(-L / 2, 0.3, -D / 2, L / 2, H, -D / 2 + 0.4)
    put("shop", 0.0, bx(-L / 2 + 0.4, 0.3, -D / 2 + 0.4, L / 2 - 0.4, H - 0.4, -D / 2 + 0.41))
    for x in (-L / 6, L / 6):
        put("cream", 0.05, bx(x - 0.5, 0.3, D / 2 - 1.0, x + 0.5, H, D / 2))
        kbox(x - 0.5, 0.3, D / 2 - 1.0, x + 0.5, H, D / 2)
    put("alu", 0.08, bx(-L / 2 - 0.3, H, -D / 2 - 0.3, L / 2 + 0.3, H + 0.6, D / 2 + 3.2))
    put("cyan", 0.02, bx(-L / 2 - 0.32, H - 0.9, D / 2 + 3.2, L / 2 + 0.32, H, D / 2 + 3.35))
    for x in (-L / 2 + 0.2, L / 2 - 0.2):
        put("steel", 0.02, bx(x - 0.15, 0.3, D / 2 + 2.9, x + 0.15, H - 0.9, D / 2 + 3.2))
    kbox(-L / 2 - 0.3, H - 0.9, -D / 2 - 0.3, L / 2 + 0.3, H + 0.6, D / 2 + 3.35)
    put("cyan", 0.0, bx(-L / 2, H - 1.6, -D / 2 - 0.01, L / 2, H - 1.0, -D / 2))
    for sx in (-1, 1):
        put("cyan", 0.0, bx(sx * L / 2 - (0.01 if sx < 0 else 0), H - 1.6, -D / 2, sx * L / 2 + (0.01 if sx > 0 else 0), H - 1.0, D / 2))
    sign("HE-3 FILLING", H - 0.85, D / 2 + 3.36, 9.0, 0.75)
    for k in range(3):                                                         # charging posts, one per bay
        x = -L / 3 + k * L / 3
        put("light", 0.03, bx(x - 0.5, 0.3, -1.0, x + 0.5, 2.2, -0.2))
        put("he3", 0.0, bx(x - 0.3, 1.5, -0.2, x + 0.3, 1.9, -0.19))
        put("dark", 0.0, strut((x, 2.0, -0.6), (x, H, -0.6), 0.08, 5))
        kbox(x - 0.5, 0.3, -1.0, x + 0.5, 2.2, -0.2)


def canister_rack(n=6):
    """a rack of charged He-3 canisters along x: a dark base, steel posts and yellow rails, two rows of canisters each with
    its glowing ring"""
    L = n * 1.5
    put("dark", 0.03, bx(-L / 2, 0, -1.2, L / 2, 0.4, 1.2))
    for x in (-L / 2 + 0.1, 0.0, L / 2 - 0.1):
        for s in (-1, 1):
            put("steel", 0.0, bx(x - 0.07, 0.4, s * 1.1 - 0.07, x + 0.07, 2.5, s * 1.1 + 0.07))
    for s in (-1, 1):
        put("hazard", 0.0, bx(-L / 2, 2.4, s * 1.1 - 0.1, L / 2, 2.6, s * 1.1 + 0.1))
    for i in range(n):
        for s in (-0.5, 0.5):
            x = -L / 2 + 0.75 + i * 1.5
            put("alu", 0.02, cyl(x, 1.3, s, 0.42, 1.8, 10))
            put("he3", 0.0, cyl(x, 1.9, s, 0.44, 0.16, 10))
            put("dark", 0.0, cyl(x, 2.28, s, 0.16, 0.16, 6))
    kbox(-L / 2, 0, -1.2, L / 2, 2.6, 1.2)


def yard_pad(w=30.0, d=18.0):
    """the container yard's slab, w along x, d deep, a yellow kerb line round it"""
    put("yardslab", 0.04, bx(-w / 2, 0, -d / 2, w / 2, 0.3, d / 2))
    kbox(-w / 2, 0, -d / 2, w / 2, 0.3, d / 2)
    for (ax, az, bx_, bz) in ((-w / 2, -d / 2, w / 2, -d / 2 + 0.3), (-w / 2, d / 2 - 0.3, w / 2, d / 2),
                              (-w / 2, -d / 2, -w / 2 + 0.3, d / 2), (w / 2 - 0.3, -d / 2, w / 2, d / 2)):
        put("hazard", 0.0, bx(ax, 0.3, az, bx_, 0.31, bz))


def apron(w, d, bays=0):
    """a parking apron w along x, d deep: the apron slab, bays marked along its +z and -z edges"""
    put("apron", 0.03, bx(-w / 2, 0, -d / 2, w / 2, 0.15, d / 2))
    kbox(-w / 2, 0, -d / 2, w / 2, 0.15, d / 2)
    if bays:
        for s in (-1, 1):
            for i in range(bays + 1):
                x = -w / 2 + 1.0 + i * (w - 2.0) / bays
                put("cream", 0.0, bx(x - 0.08, 0.15, s * d / 2 - (5.5 if s > 0 else -0.5) - (0 if s > 0 else 5.0), x + 0.08, 0.16,
                                     s * d / 2 - (0.5 if s > 0 else -5.5) - (0 if s > 0 else 5.0)))


def silos(n=3, r=3.0, h=12.0, gap=7.0):
    """ore silos in a row along x: cream bins with a cyan band and dark roofs on four steel legs each, a cone under each to
    its gate, a railed walkway across their tops and a caged ladder up the end one"""
    L = (n - 1) * gap
    y0 = 6.0
    for i in range(n):
        x = -L / 2 + i * gap
        put("concrete", 0.03, bx(x - r - 0.4, 0, -r - 0.4, x + r + 0.4, 0.3, r + 0.4))
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            put("steel", 0.03, bx(x + sx * r * 0.7 - 0.2, 0.3, sz * r * 0.7 - 0.2, x + sx * r * 0.7 + 0.2, y0 + 0.5, sz * r * 0.7 + 0.2))
        put("dark", 0.04, xf(lathe([(0.55, y0 - 3.4), (r, y0), (0.0, y0)], 18), (x, 0, 0)))
        put("cream", 0.08, cyl(x, y0 + h / 2, 0, r, h, 18))
        put("cyan", 0.0, cyl(x, y0 + h - 2.2, 0, r + 0.02, 0.8, 18))
        put("gold", 0.0, cyl(x, y0 + h - 1.3, 0, r + 0.025, 0.12, 18))
        put("dark", 0.04, xf(lathe([(r, y0 + h), (r * 0.25, y0 + h + 1.4), (0.0, y0 + h + 1.4)], 18), (x, 0, 0)))
        put("hazard", 0.02, bx(x - 0.5, y0 - 4.0, -0.5, x + 0.5, y0 - 3.4, 0.5))
        kcyl(x, 0, r, y0 - 3.4, y0 + h + 1.0)
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            kbox(x + sx * r * 0.7 - 0.2, 0.3, sz * r * 0.7 - 0.2, x + sx * r * 0.7 + 0.2, y0, sz * r * 0.7 + 0.2)
    yw = y0 + h + 1.0
    put("alu", 0.02, bx(-L / 2 - 1.0, yw - 0.15, -0.7, L / 2 + 1.0, yw, 0.7))
    rail("alu", [(-L / 2 - 1.0, yw, -0.7), (L / 2 + 1.0, yw, -0.7)], h=1.0, r=0.035, every=1.6)
    rail("alu", [(-L / 2 - 1.0, yw, 0.7), (L / 2 + 1.0, yw, 0.7)], h=1.0, r=0.035, every=1.6)
    cage_ladder(L / 2 + r + 0.25, 0.0, 0.3, y0 + h, PI / 2)


def substation():
    """a fenced substation, 20 by 12: a concrete pad, three transformers (dark tanks with fins, white insulators, cyan
    tops), bus bars on two portal frames, the fence round it with its gate on +z"""
    put("concrete", 0.03, bx(-10.0, 0, -6.0, 10.0, 0.2, 6.0))
    kbox(-10.0, 0, -6.0, 10.0, 0.2, 6.0)
    for k in range(3):
        x = -6.0 + k * 6.0
        put("dark", 0.05, bx(x - 1.4, 0.2, -1.2, x + 1.4, 3.0, 1.2))
        put("cyan", 0.02, bx(x - 1.5, 3.0, -1.3, x + 1.5, 3.3, 1.3))
        for j in range(5):
            for s in (-1, 1):
                put("steel", 0.0, bx(x - 1.2 + j * 0.6 - 0.05, 0.5, s * 1.2 - (0.35 if s < 0 else 0), x - 1.2 + j * 0.6 + 0.05, 2.7, s * 1.2 + (0.35 if s > 0 else 0)))
        for dx in (-0.8, 0.0, 0.8):
            put("light", 0.02, cyl(x + dx, 3.9, 0, 0.16, 1.2, 8))
            for y in (3.6, 3.9, 4.2):
                put("light", 0.0, cyl(x + dx, y, 0, 0.26, 0.08, 8))
            put("steel", 0.0, strut((x + dx, 4.5, 0), (x + dx, 6.6, 0), 0.04, 4))
        kbox(x - 1.4, 0.2, -1.6, x + 1.4, 3.3, 1.6)
    for x in (-9.0, 9.0):
        for z in (-1.0, 1.0):
            put("steel", 0.02, bx(x - 0.15, 0.2, z - 0.15, x + 0.15, 7.0, z + 0.15))
        put("steel", 0.02, bx(x - 0.15, 6.6, -1.2, x + 0.15, 7.0, 1.2))
    for dx in (-0.8, 0.0, 0.8):
        put("alu", 0.0, strut((-9.0, 6.6, dx), (9.0, 6.6, dx), 0.06, 5))
    for (ax, az, bx2, bz) in ((-10, -6, 10, -6), (10, -6, 10, 6), (-10, 6, -10, -6), (-10, 6, -2.5, 6), (2.5, 6, 10, 6)):
        fence_run(ax, az, bx2, bz, h=2.4, every=2.5)


# =====================================================================================================================
# THE PLAZA

def plaza_he(r=14.0):
    """the Exchange's plaza at the drive's end: pale paving, a cyan ring and a gold line at its rim, four benches"""
    put("pave2", 0.02, cyl(0, 0.03, 0, r, 0.06, 48))
    put("stone2", 0.0, cyl(0, 0.065, 0, r * 0.55, 0.01, 40))
    put("cyan", 0.0, sector([(r - 0.6, 0.06), (r - 0.3, 0.06), (r - 0.3, 0.075), (r - 0.6, 0.075)], 0, TAU, 48))
    put("gold", 0.0, sector([(r * 0.55 - 0.1, 0.07), (r * 0.55, 0.07), (r * 0.55, 0.08), (r * 0.55 - 0.1, 0.08)], 0, TAU, 40))
    for k in range(4):
        with at(0, 0, PI / 4 + k * PI / 2):
            with at(0, r - 2.2, PI):
                bench_metal(2.6)


def monument():
    """a great He-3 canister on a plinth, the Exchange's emblem: cream with gold caps, three glowing bands, a steel cage"""
    put("stone2", 0.06, bx(-3.0, 0, -3.0, 3.0, 1.2, 3.0))
    put("gold", 0.0, bx(-3.01, 0.9, -3.01, 3.01, 1.0, 3.01))
    kbox(-3.0, 0, -3.0, 3.0, 1.2, 3.0)
    y0, y1, r = 1.2, 9.4, 1.9
    put("gold", 0.04, cyl(0, y0 + 0.3, 0, r + 0.1, 0.6, 24))
    put("cream", 0.08, cyl(0, (y0 + y1) / 2 + 0.3, 0, r, y1 - y0 - 0.6, 24))
    put("gold", 0.05, ball(0, y1 - 0.3, 0, r, 24, 8, (1, 0.45, 1)))
    for y in (3.6, 5.4, 7.2):
        put("he3", 0.0, cyl(0, y, 0, r + 0.02, 0.35, 24))
    put("steel", 0.02, cyl(0, y1 + 0.6, 0, 0.35, 0.8, 10))
    put("dark", 0.0, xf(torus(0.4, 0.08, 12, 4), (0, y1 + 0.9, 0)))
    for i in range(6):
        a = TAU * (i + 0.5) / 6
        put("steel", 0.0, strut((math.cos(a) * (r + 0.25), y0 + 0.6, math.sin(a) * (r + 0.25)), (math.cos(a) * (r + 0.25), y1 - 0.6, math.sin(a) * (r + 0.25)), 0.07, 5))
    for y in (y0 + 0.6, y1 - 0.6):
        put("steel", 0.0, xf(torus(r + 0.25, 0.07, 24, 4), (0, y, 0)))
    kcyl(0, 0, r + 0.3, 1.2, y1 + 1.0)


# =====================================================================================================================
# THE OFFICE, two drafts (its front toward +z, onto the drive; its long side along x)

def office_a():
    """A, "Ledger": a slab 48 by 16 m of ten glass floors between cream fins, its ends cream with a cyan stripe, on a glazed
    two-storey podium; the day's prices up its +x end (a `quotes` board 12 by 18 m); a glazed boardroom cantilevered off its
    top over the drive on two struts; a lit crown; on the roof the name on a frame, both faces, the plant house, two lamps"""
    put("stone2", 0.04, bx(-29.0, 0, -13.0, 29.0, 0.4, 15.0))
    kbox(-29.0, 0, -13.0, 29.0, 0.4, 15.0)
    # the podium: glass between fins on three sides, the back solid, its roof slab
    Pw, Pz0, Pz1, Ph = 27.0, -11.0, 10.0, 9.0
    put("pane", 0.0, bx(-Pw + 0.3, 0.4, Pz0 + 0.3, Pw - 0.3, Ph, Pz1 - 0.3))
    put("cream", 0.08, bx(-Pw, 0.4, Pz0, Pw, Ph, Pz0 + 2.0))
    kbox(-Pw, 0.4, Pz0, Pw, Ph, Pz1)
    for i in range(19):
        x = -Pw + 0.15 + i * (2 * Pw - 0.3) / 18
        put("cream", 0.015, bx(x - 0.18, 0.4, Pz1 - 0.35, x + 0.18, Ph, Pz1 + 0.5))
    for sx in (-1, 1):
        for i in range(7):
            z = Pz0 + 2.0 + i * (Pz1 - Pz0 - 2.0) / 6
            put("cream", 0.015, bx(sx * Pw - 0.35, 0.4, z - 0.18, sx * Pw + 0.5, Ph, z + 0.18))
    put("cream", 0.1, bx(-Pw - 0.4, Ph, Pz0 - 0.4, Pw + 0.4, Ph + 1.0, Pz1 + 0.6))
    put("cyan", 0.0, bx(-Pw - 0.41, Ph + 0.2, Pz1 + 0.6, Pw + 0.41, Ph + 0.75, Pz1 + 0.61))
    kbox(-Pw - 0.4, Ph, Pz0 - 0.4, Pw + 0.4, Ph + 1.0, Pz1 + 0.6)
    rail("alu", [(-Pw - 0.2, Ph + 1.0, Pz1 + 0.4), (Pw + 0.2, Ph + 1.0, Pz1 + 0.4)], h=1.1, r=0.04, every=2.0)
    # the entrance: a cyan canopy on two posts, the doors, the name on its fascia
    put("cyan", 0.06, bx(-9.0, 6.4, Pz1 + 0.5, 9.0, 7.0, Pz1 + 6.5))
    put("gold", 0.0, bx(-9.01, 6.4, Pz1 + 6.5, 9.01, 6.5, Pz1 + 6.51))
    for sx in (-1, 1):
        put("cream", 0.03, cyl(sx * 8.0, 3.2, Pz1 + 6.0, 0.3, 6.4, 10))
        kcyl(sx * 8.0, Pz1 + 6.0, 0.3, 0.0, 6.4)
    kbox(-9.0, 6.4, Pz1 + 0.5, 9.0, 7.0, Pz1 + 6.5)
    put("gold", 0.03, bx(-4.6, 0.4, Pz1 + 0.5, 4.6, 5.2, Pz1 + 0.7))
    put("dark", 0.0, bx(-4.2, 0.4, Pz1 + 0.7, 4.2, 4.8, Pz1 + 0.71))
    for i in range(4):
        put("pane", 0.0, bx(-4.1 + i * 2.06, 0.5, Pz1 + 0.71, -2.2 + i * 2.06, 4.6, Pz1 + 0.72))
    sign("HE-3 EXCHANGE", 6.42, Pz1 + 6.52, 14.0, 0.55)
    # the slab: cream, a ribbon of glass on each floor front and back, fins; the ends with a cyan stripe
    S0, S1, y0, y1, FL = 24.0, 8.0, Ph + 1.0, 50.0, 4.0
    put("cream", 0.14, bx(-S0, y0, -S1, S0, y1, S1))
    kbox(-S0, y0, -S1, S0, y1, S1)
    for s in (1, -1):
        y = y0 + 0.9
        while y + 2.4 < y1:
            put("pane", 0.0, bx(-S0 + 0.8, y, s * S1 - (0.004 if s < 0 else 0), S0 - 0.8, y + 2.5, s * S1 + (0.004 if s > 0 else 0)))
            y += FL
        for i in range(17):
            x = -S0 + 0.8 + i * (2 * S0 - 1.6) / 16
            put("cream", 0.015, bx(x - 0.15, y0, s * S1 - (0.6 if s < 0 else 0), x + 0.15, y1, s * S1 + (0.6 if s > 0 else 0)))
    put("cyan", 0.0, bx(-S0 - 0.005, y0, -1.0, -S0, y1, 1.0))                       # a cyan stripe up each end
    put("cyan", 0.0, bx(S0, y0, -S1 + 0.6, S0 + 0.005, y1, -S1 + 2.0))
    # the prices up the +x end
    with at(S0 + 0.3, 0, PI / 2):
        put("navy", 0.05, bx(-6.3, 19.6, -0.3, 6.3, 38.4, 0.3))
        put("cyan", 0.02, bx(-6.4, 38.4, -0.35, 6.4, 38.8, 0.35))
        put("gold", 0.0, bx(-6.31, 19.3, -0.31, 6.31, 19.6, 0.31))
        if BUILD[0]:
            mark("quotes", 20.0, w=12.0, h=18.0, yaw=round(_yaw(), 4))
        else:
            for row in range(4):
                put("ticker", 0.0, bx(-5.4, 21.0 + row * 4.2, 0.3, 5.4, 23.6 + row * 4.2, 0.31))
        kbox(-6.3, 19.3, -0.3, 6.3, 38.8, 0.3)
    # the crown: a cornice, a lit band behind cream mullions, a cap
    put("cyan", 0.06, bx(-S0 - 0.4, y1, -S1 - 0.4, S0 + 0.4, y1 + 0.8, S1 + 0.4))
    put("cyan_lit", 0.0, bx(-S0 + 0.8, y1 + 0.8, -S1 + 0.8, S0 - 0.8, y1 + 3.6, S1 - 0.8))
    for s in (1, -1):
        for i in range(13):
            x = -S0 + 0.8 + i * (2 * S0 - 1.6) / 12
            put("cream", 0.01, bx(x - 0.2, y1 + 0.8, s * (S1 - 0.8) - 0.2, x + 0.2, y1 + 3.6, s * (S1 - 0.8) + 0.2))
    put("cream", 0.06, bx(-S0, y1 + 3.6, -S1, S0, y1 + 4.4, S1))
    put("gold", 0.0, bx(-S0 - 0.005, y1 + 3.9, -S1 - 0.005, S0 + 0.005, y1 + 4.02, S1 + 0.005))
    kbox(-S0 - 0.4, y1, -S1 - 0.4, S0 + 0.4, y1 + 4.4, S1 + 0.4)
    # the boardroom: a glazed box off the front at the top floors, on two struts from the face
    bx0, bx1, bz0, bz1, by0, by1 = -10.0, 10.0, S1, S1 + 7.0, 41.0, 47.4
    put("navy", 0.06, bx(bx0, by0, bz0, bx1, by0 + 0.6, bz1))
    put("pane", 0.0, bx(bx0 + 0.3, by0 + 0.6, bz0, bx1 - 0.3, by1 - 0.5, bz1 - 0.3))
    put("cream", 0.06, bx(bx0, by1 - 0.5, bz0, bx1, by1, bz1))
    put("gold", 0.0, bx(bx0 - 0.005, by1 - 0.3, bz1 - 0.005, bx1 + 0.005, by1 - 0.2, bz1 + 0.005))
    for x in (bx0, bx1):
        for z in (bz1 - 0.15,):
            put("cream", 0.02, bx(x - 0.15 if x > 0 else x, by0 + 0.6, z - 0.15, x if x > 0 else x + 0.15, by1 - 0.5, z + 0.15))
    for i in range(1, 8):
        x = bx0 + i * (bx1 - bx0) / 8
        put("cream", 0.0, bx(x - 0.1, by0 + 0.6, bz1 - 0.31, x + 0.1, by1 - 0.5, bz1 - 0.2))
    kbox(bx0, by0, bz0, bx1, by1, bz1)
    for sx in (-1, 1):
        put("cream", 0.03, strut((sx * 8.5, 32.6, S1 + 0.1), (sx * 8.5, by0 + 0.1, bz1 - 0.6), 0.32, 8))
        put("steel", 0.02, bx(sx * 8.5 - 0.6, 32.0, S1, sx * 8.5 + 0.6, 33.2, S1 + 0.25))
    # the roof: the plant house, the name on its frame (both faces), two red lamps
    yr = y1 + 4.4
    put("light", 0.06, bx(-8.0, yr, -6.0, 8.0, yr + 3.2, -1.0))
    put("cyan", 0.0, bx(-8.01, yr + 2.6, -6.01, 8.01, yr + 3.0, -0.99))
    kbox(-8.0, yr, -6.0, 8.0, yr + 3.2, -1.0)
    for x in (-15.0, -5.0, 5.0, 15.0):
        put("steel", 0.02, bx(x - 0.2, yr, 2.8, x + 0.2, yr + 6.8, 3.2))
        kbox(x - 0.2, yr, 2.8, x + 0.2, yr + 6.8, 3.2)
    put("navy", 0.05, bx(-17.5, yr + 4.0, 2.7, 17.5, yr + 7.6, 3.3))
    put("cyan", 0.02, bx(-17.6, yr + 7.6, 2.65, 17.6, yr + 7.9, 3.35))
    kbox(-17.5, yr + 4.0, 2.7, 17.5, yr + 7.9, 3.3)
    sign("HE-3 EXCHANGE", yr + 4.2, 3.31, 33.0, 3.2)
    with at(0, 0, PI):
        sign("HE-3 EXCHANGE", yr + 4.2, -2.69, 33.0, 3.2)
    for x in (-S0 + 1.0, S0 - 1.0):
        with at(x, -S1 + 1.0):
            put("steel", 0.0, cyl(0, yr + 0.6, 0, 0.12, 1.2, 6))
            blinker(yr + 1.4, 0.4)
    rail_loop(rect(-S0 + 0.4, -S1 + 0.4, S0 - 0.4, S1 - 0.4), yr)


def office_b():
    """B, "Holder": a round tower of glass floors between cream bands (r 10.5, to 56 m) on a round glazed podium, inside a
    guide frame of twelve cyan columns and navy ring girders (a gas holder's); the live ticker on the frame at 34 m; on top
    a cream cup and the great He-3 sphere in cream and gold with its lit band, the red lamp on its crown; the entrance under
    a cyan canopy on +z with the name"""
    put("stone2", 0.04, cyl(0, 0.2, 0, 21.0, 0.4, 64))
    kcyl(0, 0, 21.0, 0, 0.4)
    R, Ph = 17.0, 8.0
    put("pane", 0.0, cyl(0, (0.4 + Ph) / 2, 0, R, Ph - 0.4, 64))
    kcyl(0, 0, R + 0.5, 0.4, Ph)
    for i in range(40):
        a = TAU * (i + 0.5) / 40
        if abs((a - PI / 2 + PI) % TAU - PI) < 0.32:
            continue
        with at(0, 0, a):
            put("cream", 0.015, bx(-0.18, 0.4, R - 0.05, 0.18, Ph, R + 0.7))
    put("cream", 0.1, cyl(0, Ph + 0.5, 0, R + 0.8, 1.0, 64))
    put("cyan", 0.0, sector([(R + 0.8, Ph + 0.1), (R + 0.81, Ph + 0.1), (R + 0.81, Ph + 0.7), (R + 0.8, Ph + 0.7)], 0, TAU, 64))
    kcyl(0, 0, R + 0.8, Ph, Ph + 1.0)
    # the entrance on +z: doors in a gold frame, the cyan canopy on two posts, the name
    zf = math.sqrt(R * R - 4.6 ** 2)
    put("gold", 0.03, bx(-4.6, 0.4, zf - 0.3, 4.6, 5.0, R + 0.3))
    put("dark", 0.0, bx(-4.2, 0.4, R + 0.3, 4.2, 4.6, R + 0.31))
    for i in range(4):
        put("pane", 0.0, bx(-4.1 + i * 2.06, 0.5, R + 0.31, -2.2 + i * 2.06, 4.4, R + 0.32))
    put("cyan", 0.06, bx(-8.0, 6.0, R - 0.5, 8.0, 6.6, R + 6.0))
    put("gold", 0.0, bx(-8.01, 6.0, R + 6.0, 8.01, 6.1, R + 6.01))
    for sx in (-1, 1):
        put("cream", 0.03, cyl(sx * 7.0, 3.0, R + 5.5, 0.3, 6.0, 10))
        kcyl(sx * 7.0, R + 5.5, 0.3, 0.0, 6.0)
    kbox(-8.0, 6.0, R - 0.5, 8.0, 6.6, R + 6.0)
    sign("HE-3 EXCHANGE", 6.02, R + 6.02, 13.0, 0.52)
    # the tower
    T, y0, y1, FL = 10.5, Ph + 1.0, 56.0, 4.0
    put("cream", 0.14, cyl(0, (y0 + y1) / 2, 0, T, y1 - y0, 48))
    kcyl(0, 0, T, y0, y1)
    y = y0 + 0.9
    while y + 2.4 < y1:
        put("pane", 0.0, sector([(T - 0.02, y), (T + 0.006, y), (T + 0.006, y + 2.6), (T - 0.02, y + 2.6)], 0, TAU, 48))
        y += FL
    # the guide frame: twelve columns, the ring girders, radial ties to the tower at each ring
    C = 13.2
    rings = (21.0, 33.0, 37.6, 49.0, 59.0)
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        with at(0, 0, a):
            put("cyan", 0.04, bx(-0.4, Ph + 1.0, C - 0.4, 0.4, 60.0, C + 0.4))
            kbox(-0.4, Ph + 1.0, C - 0.4, 0.4, 60.0, C + 0.4)
            for k, yr in enumerate(rings[:-1]):
                put("cream", 0.0, bx(-0.2, yr + 0.1, T - 0.05, 0.2, yr + 0.6, C - 0.4))
    for yr in rings:
        put("navy", 0.06, sector([(C - 0.6, yr), (C + 0.6, yr), (C + 0.6, yr + 0.8), (C - 0.6, yr + 0.8)], 0, TAU, 48))
        carc(C - 0.6, C + 0.6, yr, yr + 0.8, 0.0, TAU, math.radians(15))
        put("gold", 0.0, sector([(C + 0.6, yr + 0.32), (C + 0.605, yr + 0.32), (C + 0.605, yr + 0.46), (C + 0.6, yr + 0.46)], 0, TAU, 48))
    ticker_drum(C + 0.75, 33.9, 3.6, seg=48, speed=0.012)
    # the crown: the frame's top ring tied in, a cream cup, the sphere, the red lamp
    put("cream", 0.06, cyl(0, y1 + 0.5, 0, T + 0.4, 1.0, 48))
    put("cyan", 0.0, sector([(T + 0.4, y1 + 0.2), (T + 0.41, y1 + 0.2), (T + 0.41, y1 + 0.8), (T + 0.4, y1 + 0.8)], 0, TAU, 48))
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        with at(0, 0, a):
            put("cream", 0.02, bx(-0.25, 58.6, T - 1.0, 0.25, 59.4, C - 0.6))
    put("cream", 0.08, lathe([(3.2, y1 + 1.0), (4.4, y1 + 3.0), (5.6, y1 + 4.6), (5.6, y1 + 5.0), (0.0, y1 + 5.0)], 36))
    put("gold", 0.0, xf(torus(5.62, 0.1, 36, 4), (0, y1 + 4.8, 0)))
    kcyl(0, 0, 5.6, y1 + 1.0, y1 + 5.0)
    rs, cy = 7.5, y1 + 5.0 + 7.5 - 1.2
    put("cream", 0.12, ball(0, cy, 0, rs, 32, 18))
    put("gold", 0.0, xf(torus(rs + 0.02, 0.18, 36, 5), (0, cy, 0)))
    for s in (-1, 1):
        lat = s * 0.55
        put("gold", 0.0, xf(torus(rs * math.cos(lat) + 0.01, 0.12, 32, 4), (0, cy + rs * math.sin(lat), 0)))
    put("he3", 0.0, sector([(rs * math.cos(0.25) - 0.05, cy + rs * math.sin(0.25) - 0.25), (rs * math.cos(0.25) + 0.03, cy + rs * math.sin(0.25) - 0.25),
                            (rs * math.cos(0.29) + 0.03, cy + rs * math.sin(0.29) + 0.05), (rs * math.cos(0.29) - 0.05, cy + rs * math.sin(0.29) + 0.05)], 0, TAU, 36))
    kcyl(0, 0, rs, cy - rs * 0.55, cy)
    kdome(cy, rs, 9)
    put("gold", 0.03, cyl(0, cy + rs + 0.3, 0, 0.6, 0.8, 12))
    with at(0, 0):
        blinker(cy + rs + 1.1, 0.5)


# =====================================================================================================================
# THE LIVELY WORKS (B's draft 2): the vehicles the game drives round its loops, and the buildings round them

@contextmanager
def sub(role, **ex):
    """a pivot under the current one (or ROOT) at the current frame's origin, its parts built in its own frame; for a
    vehicle's moving parts (the stacker's boom and spreader, the truck's bed and its load). In the drafts, in place"""
    if not BUILD[0]:
        yield
        return
    p = _M[-1] @ Vector((0, 0, 0))
    _MARKS[0] += 1
    par = PARENT[0] or ROOT
    piv = pivot(f"{PFX}{role}{_MARKS[0]}", tuple(p), par, role=role, **ex)
    prev = PARENT[0]
    PARENT[0] = piv
    _M.append(Matrix.Identity(4))
    try:
        yield
    finally:
        _M.pop()
        PARENT[0] = prev


def wheel(x, y, z, r, w, hub="steel"):
    """a wheel on an axle along x: the tyre, its tread ribs, the hub"""
    put("tire", 0.04, cyl(x, y, z, r, w, 16, rot=(0, 0, PI / 2)))
    put(hub, 0.02, cyl(x + (w / 2 + 0.02) * (1 if x > 0 else -1), y, z, r * 0.55, 0.06, 12, rot=(0, 0, PI / 2)))
    put("dark", 0.0, cyl(x + (w / 2 + 0.05) * (1 if x > 0 else -1), y, z, r * 0.18, 0.06, 8, rot=(0, 0, PI / 2)))


def beacon(x, y, z):
    """an amber beacon on a short stalk"""
    put("dark", 0.0, cyl(x, y + 0.1, z, 0.12, 0.2, 8))
    put("amber", 0.0, cyl(x, y + 0.35, z, 0.16, 0.3, 10))


def reach_stacker():
    """a reach stacker, its front toward +z: a cream chassis on two big drive wheels and two steering wheels, the yellow
    counterweight at the back, the glazed cab in the middle, an amber beacon; the boom (a `lift` pivot at its heel, pitched by
    the game) reaching forward over the cab, at its tip the spreader across x (a `spreader` pivot the game keeps level),
    where the game hangs a container (a `box` pivot: the container's top middle, its long side along x)"""
    put("cream", 0.06, bx(-1.6, 0.9, -4.0, 1.6, 1.9, 3.4))
    put("cyan", 0.0, bx(-1.61, 1.4, -4.01, 1.61, 1.6, 3.41))
    for sx in (-1, 1):
        wheel(sx * 1.85, 1.0, 2.3, 1.0, 0.75)
        wheel(sx * 1.8, 0.85, -2.9, 0.85, 0.6)
        put("dark", 0.03, bx(sx * 1.6 - (0.0 if sx > 0 else 0.6), 1.9, 1.3, sx * 1.6 + (0.6 if sx > 0 else 0.0), 2.1, 3.3))
    put("hazard", 0.06, bx(-1.6, 1.2, -4.7, 1.6, 3.0, -3.4))
    for i in range(4):
        put("dark", 0.0, bx(-1.61, 1.4 + i * 0.4, -4.71, 1.61, 1.55 + i * 0.4, -4.7))
    put("cream", 0.05, bx(-1.0, 1.9, -3.3, 1.0, 2.9, -1.6))                       # the engine hood
    put("cream", 0.05, bx(-0.9, 1.9, -1.5, 0.9, 4.0, 0.6))                        # the cab
    put("pane", 0.0, bx(-0.8, 2.7, 0.6, 0.8, 3.8, 0.61))
    for sx in (-1, 1):
        put("pane", 0.0, bx(sx * 0.9 - (0.01 if sx < 0 else 0), 2.7, -1.3, sx * 0.9 + (0.01 if sx > 0 else 0), 3.8, 0.4))
    put("cyan", 0.02, bx(-1.0, 4.0, -1.6, 1.0, 4.15, 0.7))
    beacon(0.6, 4.15, -1.2)
    for sx in (-1, 1):
        put("lamp", 0.0, bx(sx * 1.2 - 0.2, 1.6, 3.4, sx * 1.2 + 0.2, 1.8, 3.42))
    for sx in (-1, 1):                                                             # the boom's heel brackets
        put("steel", 0.02, bx(sx * 0.65 - 0.12, 1.9, -3.6, sx * 0.65 + 0.12, 3.8, -2.4))
    put("steel", 0.0, cyl(0, 3.4, -3.0, 0.14, 1.6, 8, rot=(0, 0, PI / 2)))
    with at(0, -3.0, 0, 3.4):
        with sub("lift"):
            put("hazard", 0.04, bx(-0.5, -0.45, -0.4, 0.5, 0.45, 6.6))
            put("steel", 0.03, bx(-0.38, -0.34, 6.4, 0.38, 0.34, 8.7))
            put("dark", 0.0, bx(-0.51, 0.15, 0.4, 0.51, 0.3, 6.2))
            put("steel", 0.02, cyl(0, -0.6, 2.4, 0.18, 2.6, 8, rot=(PI / 2 + 0.55, 0, 0)))   # the lift ram's barrel
            with at(0, 8.6, 0, 0):
                with sub("spreader"):
                    put("steel", 0.03, cyl(0, -0.35, 0, 0.2, 0.7, 8))
                    put("hazard", 0.04, bx(-3.3, -0.95, -0.4, 3.3, -0.55, 0.4))
                    put("dark", 0.0, bx(-3.95, -0.9, -1.7, -3.55, -0.6, 1.7))
                    put("dark", 0.0, bx(3.55, -0.9, -1.7, 3.95, -0.6, 1.7))
                    for sx in (-1, 1):
                        put("steel", 0.0, bx(sx * 3.75 - 0.1, -1.0, -1.6, sx * 3.75 + 0.1, -0.85, 1.6))
                    with at(0, 0, 0, -1.0):
                        with sub("box"):
                            pass


def haul_truck():
    """a haul truck, its front toward +z: big tyres, the frame, the radiator and the upper deck with the cab on its left,
    the ladder up the front, an amber beacon; the bed (a `lift` pivot at its rear hinge, tipped by the game) with its
    canopy over the cab, the ore heaped in it (a `load` pivot the game shows when loaded)"""
    for sx in (-1, 1):
        wheel(sx * 1.95, 1.3, 3.1, 1.3, 0.9)
        wheel(sx * 1.85, 1.3, -2.6, 1.3, 1.3)
        put("hazard", 0.03, bx(sx * 1.4 - (0.0 if sx > 0 else 0.95), 2.55, 2.0, sx * 1.4 + (0.95 if sx > 0 else 0.0), 2.75, 4.3))
    put("dark", 0.05, bx(-0.9, 1.0, -4.6, 0.9, 2.0, 4.6))
    put("cream", 0.06, bx(-1.4, 1.2, 3.3, 1.4, 2.8, 5.2))                         # the engine and radiator
    put("dark", 0.0, bx(-1.0, 1.4, 5.2, 1.0, 2.5, 5.21))
    for i in range(5):
        put("steel", 0.0, bx(-0.95, 1.5 + i * 0.2, 5.21, 0.95, 1.56 + i * 0.2, 5.25))
    put("alu", 0.03, bx(-2.4, 2.8, 2.0, 2.4, 3.0, 5.2))                           # the deck
    rail("alu", [(-2.35, 3.0, 5.15), (2.35, 3.0, 5.15), (2.35, 3.0, 2.1)], h=0.9, r=0.035, every=1.2)
    put("cream", 0.05, bx(-2.3, 3.0, 2.3, -0.8, 4.9, 4.4))                        # the cab
    put("pane", 0.0, bx(-2.2, 3.9, 4.4, -0.9, 4.7, 4.41))
    put("pane", 0.0, bx(-2.31, 3.9, 2.6, -2.3, 4.7, 4.1))
    put("cyan", 0.02, bx(-2.35, 4.9, 2.25, -0.75, 5.0, 4.45))
    beacon(-1.5, 5.0, 2.7)
    for i in range(7):                                                            # the ladder up the front
        put("steel", 0.0, bx(1.6, 0.5 + i * 0.36, 5.2, 2.2, 0.55 + i * 0.36, 5.45))
    for sx in (1.6, 2.2):
        put("steel", 0.0, bx(sx - 0.04, 0.4, 5.3, sx + 0.04, 3.0, 5.38))
    for sx in (-1, 1):
        put("lamp", 0.0, bx(sx * 1.05 - 0.2, 2.6, 5.2, sx * 1.05 + 0.2, 2.75, 5.22))
    with at(0, -4.4, 0, 2.2):
        with sub("lift"):
            put("hazard", 0.05, bx(-2.3, 0.0, 0.0, 2.3, 0.3, 7.0))                # floor
            for sx in (-1, 1):
                put("hazard", 0.04, bx(sx * 2.3 - (0.25 if sx > 0 else 0), 0.3, 0.0, sx * 2.3 + (0.25 if sx < 0 else 0), 2.4, 7.0))
                for k in range(3):
                    put("dark", 0.0, bx(sx * 2.3 - (0.0 if sx > 0 else 0.05), 0.5, 1.0 + k * 2.4, sx * 2.3 + (0.05 if sx > 0 else 0.0), 2.3, 1.3 + k * 2.4))
            put("hazard", 0.04, bx(-2.3, 0.3, 6.75, 2.3, 3.0, 7.0))               # the front wall and the canopy
            put("hazard", 0.04, bx(-2.4, 2.8, 7.0, 2.4, 3.05, 9.6))
            put("steel", 0.02, cyl(0, -0.15, 0.1, 0.18, 1.6, 8, rot=(0, 0, PI / 2)))
            with at(0, 3.5, 0, 0.3):
                with sub("load"):
                    put("ore", 0.04, xf(lathe([(2.0, 0.0), (1.8, 0.7), (1.1, 1.3), (0.0, 1.5)], 10), (0, 0, 0), (0, 0, 0), (1.05, 1.0, 1.55)))
                    for i, (x, z) in enumerate(((0.6, 1.2), (-0.9, -0.8), (0.2, -1.9))):
                        put("rock", 0.02, ball(x, 0.9 + 0.2 * i, z, 0.45, 5, 4))


def ore_pile(R=8.0, H=4.0):
    """the stockpile the trucks tip onto: a low mound, a few rocks, its sloped colliders"""
    N = 20
    prof = [(R, 0.0), (R * 0.72, H * 0.5), (R * 0.35, H * 0.9), (0.0, H)]
    put("ore", 0.1, lathe(prof, N))
    for i in range(6):
        a = 0.4 + i * 1.05
        put("rock", 0.03, ball(math.cos(a) * R * 0.8, 0.5, math.sin(a) * R * 0.8, 0.7, 5, 4, (1, 0.7, 1.2)))
    c, s = math.cos(PI / N), math.sin(PI / N)
    for i in range(N):
        with at(0, 0, TAU * (i + 0.5) / N):
            for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
                kslope(-r0 * s, r0 * s, r1 * c, y1, r0 * c, y0, 1.0)


def haul_track(pts, w=7.0):
    """the graded haul track round a closed loop of site points [(x, z)]: a darker apron strip, a disc at each corner"""
    P = pts + pts[:1]
    for (ax, az), (bx2, bz) in zip(P, P[1:]):
        L = math.hypot(bx2 - ax, bz - az)
        with at(ax, az, math.atan2(bx2 - ax, bz - az)):
            put("apron", 0.0, bx(-w / 2, 0.0, 0.0, w / 2, 0.04, L))
    for x, z in pts:
        put("apron", 0.0, cyl(x, 0.02, z, w / 2, 0.04, 16))


def siding(L=50.0, D=20.0, lines=()):
    """a freight apron, L along x by D: concrete, a yellow line down each side of each lane (xa, xb, z: along x), the kerb"""
    put("concrete", 0.03, bx(-L / 2, 0.0, -D / 2, L / 2, 0.12, D / 2))
    kbox(-L / 2, 0.0, -D / 2, L / 2, 0.12, D / 2)
    for xa, xb, z in lines:
        for s in (-1, 1):
            put("hazard", 0.0, bx(xa, 0.12, z + s * 2.2 - 0.08, xb, 0.13, z + s * 2.2 + 0.08))
    put("cream", 0.0, bx(-L / 2 + 0.3, 0.12, D / 2 - 0.4, L / 2 - 0.3, 0.13, D / 2 - 0.25))


def gantry_rails(xa, xb, zr):
    """the gantry's two rails along x from xa to xb at z +-zr, on an apron (0.12 high): a steel rail on a concrete beam, a
    buffer stop at each end"""
    for s in (-1, 1):
        put("concrete", 0.02, bx(xa, 0.0, s * zr - 0.8, xb, 0.135, s * zr + 0.8))           # (2 cm proud of the apron)
        put("steel", 0.0, bx(xa, 0.135, s * zr - 0.08, xb, 0.2, s * zr + 0.08))
        for x, d in ((xa, 1), (xb, -1)):
            put("hazard", 0.02, bx(min(x, x + d * 0.6), 0.135, s * zr - 0.5, max(x, x + d * 0.6), 0.9, s * zr + 0.5))
            kbox(min(x, x + d * 0.6), 0.135, s * zr - 0.5, max(x, x + d * 0.6), 0.9, s * zr + 0.5)


def load_rack(L=40.0, arms=(), y=6.0, reach=6.0):
    """the tank train's loading rack along x, L long, its pipes on portal frames at y; at each arm's x a post, and on it the
    arm, hinged at the post's top (an `arm` pivot the game swings up about x while no tank car stands under it). As built it
    is down: a boom out over +z to a filling spout over a tank car `reach` out, a hose down, a lamp"""
    pipe_rack([(-L / 2, 0.0), (L / 2, 0.0)], y=y)
    for x in arms:
        put("steel", 0.02, bx(x - 0.25, 0.0, -0.25, x + 0.25, y + 2.6, 0.25))
        kbox(x - 0.25, 0.0, -0.25, x + 0.25, y + 2.6, 0.25)
        with at(x, 0.0, 0.0, y + 2.3):
            with moving("arm"):
                put("cyan", 0.03, strut((0, 0.0, 0.0), (0, -1.0, reach), 0.16, 8))
                put("steel", 0.0, strut((0, 0.3, 0.0), (0, -0.8, reach - 0.4), 0.04, 4))
                put("dark", 0.02, cyl(0, -2.1, reach, 0.22, 2.2, 8))
                put("he3", 0.0, cyl(0, -3.05, reach, 0.24, 0.12, 8))
                put("hazard", 0.02, bx(-0.4, -1.3, reach - 0.4, 0.4, -0.95, reach + 0.4))


def workshop(L=26.0, D=16.0, H=10.0):
    """the truck workshop, L along x, D deep, its two tall bays open toward +z, lit inside: cream walls, a cyan band, an
    aluminium roof with a ridge, a gantry beam across the bays, a tyre rack and a parts cage by the side door; inside one
    bay a truck up on jacks (a `truck` mark)"""
    put("concrete", 0.05, bx(-L / 2 - 0.5, 0.0, -D / 2 - 0.5, L / 2 + 0.5, 0.2, D / 2 + 2.5))
    kbox(-L / 2 - 0.5, 0.0, -D / 2 - 0.5, L / 2 + 0.5, 0.2, D / 2 + 2.5)
    put("cream", 0.1, bx(-L / 2, 0.2, -D / 2, L / 2, H, -D / 2 + 0.4))
    put("shop", 0.0, bx(-L / 2 + 0.4, 0.2, -D / 2 + 0.4, L / 2 - 0.4, H - 0.5, -D / 2 + 0.41))
    kbox(-L / 2, 0.2, -D / 2, L / 2, H, -D / 2 + 0.4)
    for x in (-L / 2, 0.0, L / 2):
        w0, w1 = (x, x + 0.5) if x == -L / 2 else ((x - 0.5, x) if x == L / 2 else (x - 0.4, x + 0.4))
        put("cream", 0.08, bx(w0, 0.2, -D / 2, w1, H, D / 2))
        kbox(w0, 0.2, -D / 2, w1, H, D / 2)
    put("alu", 0.08, xf(extrude([(-D / 2 - 0.4, 0.0), (D / 2 + 0.4, 0.0), (D / 2 + 0.4, 0.3), (0.0, 1.4), (-D / 2 - 0.4, 0.3)], L + 0.8, "x"), (0, H, 0)))
    kbox(-L / 2, H, -D / 2, L / 2, H + 1.4, D / 2)
    put("cyan", 0.0, bx(-L / 2 - 0.01, H - 1.6, -D / 2 - 0.01, L / 2 + 0.01, H - 1.0, -D / 2))
    for sx in (-1, 1):
        put("cyan", 0.0, bx(sx * L / 2 - (0.01 if sx < 0 else 0), H - 1.6, -D / 2, sx * L / 2 + (0.01 if sx > 0 else 0), H - 1.0, D / 2))
    put("hazard", 0.03, bx(-L / 2 + 0.5, H - 1.2, D / 2 - 0.3, L / 2 - 0.5, H - 0.8, D / 2))
    put("steel", 0.02, bx(-L / 2 + 0.5, H - 2.0, -D / 2 + 0.4, L / 2 - 0.5, H - 1.7, -D / 2 + 0.8))        # the crane beam
    put("hazard", 0.02, bx(-L / 4 - 0.6, H - 2.6, -D / 2 + 0.3, -L / 4 + 0.6, H - 2.0, -D / 2 + 0.9))
    sign("TRUCK SHOP", H - 0.75, D / 2 + 0.01, 8.0, 0.65)
    for k in range(4):                                                          # a tyre rack against the +x wall
        put("tire", 0.03, cyl(L / 2 + 1.15, 1.2, -D / 2 + 2.0 + k * 1.1, 1.0, 0.9, 14, rot=(PI / 2, 0, 0)))
    put("steel", 0.02, bx(L / 2 + 0.1, 0.2, -D / 2 + 1.2, L / 2 + 2.3, 0.3, -D / 2 + 5.6))
    kbox(L / 2 + 0.1, 0.2, -D / 2 + 1.2, L / 2 + 2.2, 2.2, -D / 2 + 5.6)
    for x0 in (-L / 4 - 2.6, -L / 4 + 1.8):                                     # the jacks the truck stands on
        for z in (-2.0, 3.0):
            put("hazard", 0.02, bx(x0, 0.2, z - 0.4, x0 + 0.8, 1.4, z + 0.4))
    with at(-L / 4, 0.5):
        if BUILD[0]:
            mark("truck", 0.6, yaw=round(_yaw(), 4))


def fuel_depot(L=18.0):
    """the fuel depot: three horizontal cryo tanks on saddles in a bund, their manifold, and a fuelling island under a
    cyan canopy toward +z with two dispensers"""
    put("concrete", 0.04, bx(-L / 2, 0.0, -5.0, L / 2, 0.15, 9.0))
    kbox(-L / 2, 0.0, -5.0, L / 2, 0.15, 9.0)
    put("concrete", 0.03, bx(-L / 2, 0.15, -5.0, L / 2, 0.4, -4.6))
    for sx in (-1, 1):
        put("concrete", 0.03, bx(sx * L / 2 - (0.4 if sx > 0 else 0), 0.15, -5.0, sx * L / 2 + (0.4 if sx < 0 else 0), 0.4, 1.0))
    for k in range(3):
        x = -L / 2 + 3.0 + k * (L - 6.0) / 2
        with at(x, -1.8):
            for z in (-2.2, 2.2):
                put("concrete", 0.02, bx(-1.0, 0.15, z - 0.3, 1.0, 1.0, z + 0.3))
            put("cream", 0.08, cyl(0, 2.2, 0, 1.4, 6.4, 18, rot=(PI / 2, 0, 0)))
            for s in (-1, 1):
                put("cream", 0.05, xf(ball(0, 0, 0, 1.4, 18, 6, (1, 1, 0.45)), (0, 2.2, s * 3.2)))
            put("cyan", 0.0, cyl(0, 2.2, 1.6, 1.42, 0.4, 18, rot=(PI / 2, 0, 0)))
            put("steel", 0.02, cyl(0, 3.75, 0, 0.2, 0.5, 8))
            kbox(-1.4, 0.15, -3.9, 1.4, 3.6, 3.9)
    put("steel", 0.02, cyl(0, 0.9, 2.6, 0.15, L - 3.0, 8, rot=(0, 0, PI / 2)))
    for k in range(3):                                                         # its stands and a riser from each tank
        x = -L / 2 + 3.0 + k * (L - 6.0) / 2
        put("steel", 0.0, bx(x - 0.1, 0.15, 2.5, x + 0.1, 0.8, 2.7))
        put("steel", 0.0, strut((x, 0.9, 2.6), (x, 1.4, 1.6), 0.1, 6))
    # the island
    put("concrete", 0.03, bx(-4.0, 0.15, 5.0, 4.0, 0.35, 7.0))
    for x in (-2.0, 2.0):
        put("light", 0.03, bx(x - 0.4, 0.35, 5.6, x + 0.4, 2.0, 6.4))
        put("he3", 0.0, bx(x - 0.3, 1.4, 6.4, x + 0.3, 1.8, 6.41))
        kbox(x - 0.4, 0.15, 5.6, x + 0.4, 2.0, 6.4)
    for x in (-4.4, 4.4):
        put("cream", 0.02, cyl(x, 2.8, 6.0, 0.2, 5.3, 8))
        kcyl(x, 6.0, 0.2, 0.15, 5.45)
    put("cyan", 0.05, bx(-5.5, 5.45, 3.5, 5.5, 6.0, 8.5))
    put("lamp", 0.0, bx(-4.5, 5.43, 4.5, 4.5, 5.45, 7.5))
    kbox(-5.5, 5.45, 3.5, 5.5, 6.0, 8.5)
    sign("FUEL", 5.5, 8.51, 3.2, 0.45)


def dispatch_tower(h=14.0):
    """the dispatch tower: a cream stalk with a stair wound round a steel frame, a glazed cab overhanging on all sides with
    a cyan roof, aerials and a red lamp"""
    put("concrete", 0.03, bx(-2.5, 0.0, -2.5, 2.5, 0.2, 2.5))
    put("cream", 0.08, bx(-1.3, 0.2, -1.3, 1.3, h, 1.3))
    kbox(-1.3, 0.0, -1.3, 1.3, h, 1.3)
    for x, z in ((-2.3, -2.3), (2.3, -2.3), (2.3, 2.3), (-2.3, 2.3)):
        put("steel", 0.02, bx(x - 0.1, 0.2, z - 0.1, x + 0.1, h, z + 0.1))
    n = int(h / 3.5)
    for k in range(n):
        y = (k + 1) * h / n
        put("alu", 0.02, bx(-2.4, y - 0.12, -2.4, 2.4, y, 2.4))
        for i in range(8):
            f = i / 8
            put("alu", 0.0, bx(1.4, y - h / n + h / n * f - 0.1, -2.2 + 4.0 * f, 2.3, y - h / n + h / n * f, -1.9 + 4.0 * f))
        for xx in (1.4, 2.3):
            put("steel", 0.0, strut((xx, y - h / n - 0.1, -2.3), (xx, y - 0.05, 2.1), 0.05, 4))
        rail("alu", [(-2.35, y, -2.35), (2.35, y, -2.35), (2.35, y, 2.35), (-2.35, y, 2.35), (-2.35, y, -2.35)], h=1.0, r=0.03, every=1.6)
    put("navy", 0.04, bx(-3.2, h, -3.2, 3.2, h + 0.4, 3.2))
    for i in range(4):
        with at(0, 0, i * PI / 2):
            put("pane", 0.0, frustum([(-3.0, 3.0), (3.0, 3.0), (3.0, 3.01), (-3.0, 3.01)], [(-3.3, 3.3), (3.3, 3.3), (3.3, 3.31), (-3.3, 3.31)], h + 0.4, h + 3.0))
            put("cream", 0.01, bx(-3.3, h + 2.95, 3.0, -2.9, h + 3.05, 3.31))
    put("cyan", 0.05, bx(-3.6, h + 3.0, -3.6, 3.6, h + 3.5, 3.6))
    kbox(-3.3, h, -3.3, 3.3, h + 3.5, 3.3)
    for x, hh in ((-2.6, 3.0), (2.4, 1.8)):
        put("dark", 0.0, strut((x, h + 3.5, -2.6), (x, h + 3.5 + hh, -2.6), 0.04, 4))
    with at(0, 0):
        blinker(h + 3.9, 0.3)


def battery_bank(n=4):
    """a battery bank: n cream battery containers on a pad, each with louvres, a cyan stripe and a lit status bar, a cable
    tray along their backs on posts"""
    L = n * 3.2
    put("concrete", 0.03, bx(-L / 2 - 0.5, 0.0, -3.2, L / 2 + 0.5, 0.2, 3.2))
    kbox(-L / 2 - 0.5, 0.0, -3.2, L / 2 + 0.5, 0.2, 3.2)
    for i in range(n):
        x = -L / 2 + 1.6 + i * 3.2
        put("cream", 0.05, bx(x - 1.25, 0.2, -2.4, x + 1.25, 2.8, 2.4))
        put("cyan", 0.0, bx(x - 1.26, 2.2, -2.41, x + 1.26, 2.4, 2.41))
        for k in range(4):
            put("dark", 0.0, bx(x - 0.9, 0.6 + k * 0.32, 2.4, x + 0.9, 0.75 + k * 0.32, 2.41))
        put("he3", 0.0, bx(x - 0.6, 1.95, 2.4, x + 0.6, 2.05, 2.42))
        kbox(x - 1.25, 0.2, -2.4, x + 1.25, 2.8, 2.4)
    for x in (-L / 2, L / 2):
        put("steel", 0.02, bx(x - 0.1, 0.2, -2.9, x + 0.1, 3.2, -2.7))
    put("steel", 0.02, bx(-L / 2, 3.2, -3.0, L / 2, 3.35, -2.6))


def weighbridge(L=12.0, W=5.0):
    """a weighbridge plate on the road, L along z: a steel deck flush with low ramps at both ends, painted chequers"""
    put("steel", 0.0, bx(-W / 2, 0.0, -L / 2, W / 2, 0.06, L / 2))
    for i in range(int(L)):
        put("hazard" if i % 2 else "dark", 0.0, bx(-W / 2, 0.06, -L / 2 + i, -W / 2 + 0.3, 0.065, -L / 2 + i + 1))
        put("hazard" if i % 2 else "dark", 0.0, bx(W / 2 - 0.3, 0.06, -L / 2 + i, W / 2, 0.065, -L / 2 + i + 1))


def barrier_up(L=7.0):
    """a gate's barrier with its arm raised (traffic passes), along +x from its post"""
    put("steel", 0.03, bx(-0.35, 0, -0.35, 0.35, 1.1, 0.35))
    kbox(-0.35, 0, -0.35, 0.35, 1.1, 0.35)
    with at(0, 0, 0, 1.0):
        for i in range(int(L / 0.7)):
            a = 1.35
            r0, r1 = 0.35 + i * 0.7, 0.35 + (i + 1) * 0.7
            put("hazard" if i % 2 == 0 else "cream", 0.0, strut((math.cos(a) * r0, math.sin(a) * r0, 0), (math.cos(a) * r1, math.sin(a) * r1, 0), 0.07, 4))
