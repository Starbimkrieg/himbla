# The pirate den kit, two drafts (docs/pirate-proposals): the pieces Scrapjaw Gulch, Blackrock Den, Gloom Harbor, Rustmoon
# Hold and the pirate camps are built from (all code-built today: settlements.js shanty, wreckHull, buildDen,
# buildPirateCamp, junkHeap, lattice, searchlight, lightString). proposals/pirate_den.py stands a den up from them.
#
#   A, "Boneyard": the clans live in the ships they wrecked. The den's hall is a gutted bulk freighter lying in the yard, its
#      flank cut open into a hangar with rooms and a gallery inside; plate shacks of hull plating on girder frames, ship
#      hatches for doors and portholes for windows; the lookout a freighter's wheelhouse on a girder trestle; the Hold's
#      ring of wrecks stockaded together with plate; a camp of lean-tos round a crashed lander's cabin.
#   B, "Stackyard": the clans live in the containers they stole. The hall is a U of containers three high round a yard,
#      a catwalk along its face, the chief's hut on top under the clan's sign; container shacks with doors and windows cut
#      in, awnings, huts and second boxes on their roofs; the lookout three boxes stood on end; the Hold's ring a wall of
#      containers two high, a 40 ft box over each gate; a camp of boxes and inflatable shelters.
#
# Both: junk heaps, light strings, burn barrels, the searchlight (military_kit's), the clan's mark (a green jaw: teeth
# above and below, painted or lit). No wood (in vacuum): plate, girders, containers, inflatable fabric.
#
# exec() it with REPO and COLL set; it execs military_kit.py (and so kepler_kit.py) for the frame (at, scaled), put(), the
# shapes, the searchlight and the stand-in containers. three.js axes, metres. Each piece is built at the origin of the
# current frame, its front (door, open side) toward +z. The drafts have no colliders or pivots.

import math, os, random

exec(open(os.path.join(REPO, "tools", "blender", "military_kit.py"), encoding="utf-8").read(), globals())

PIR_HEX = {
    "rust": 0x8A4B2A, "rustdk": 0x5E3322, "bare": 0x8A8698, "hull": 0x6B6880, "hull2": 0x948EA2, "hullpale": 0xA8A2B4,
    "olive": 0x5A6A4A, "plum": 0x5A3A5A, "khaki": 0x6B5A3A, "fabric": 0x8A7A5A,
    "spoil": 0x6A6478,      # regolith dug and heaped: darker than the weathered ground (as tracks show)
    # the containers' liveries, stolen and faded
    "ox_red": 0x8A3A3A, "ox_blue": 0x3A5A7A, "ox_grey": 0x6E6A7A, "ox_green": 0x4F5A42, "ox_orange": 0xA0602A,
    "ox_teal": 0x3A6A6A, "ox_cream": 0xB8AE96,
    # the clan's green, painted and lit; windows, fires, bulbs
    "rustmoon": 0x7DFF3A, "rustmoon_lit": 0x7DFF3A, "wlit": 0xFF9F1C, "cyan_lit": 0x2EE6FF, "fire": 0xFF9F1C,
}
HEX.update(PIR_HEX)
GLOW_SLOTS.update({"rustmoon_lit": 3.0, "wlit": 2.0, "cyan_lit": 3.0, "fire": 5.0})
SLOT_COLORS.update({k: S(v) for k, v in PIR_HEX.items()})

OX = ["ox_red", "ox_blue", "ox_grey", "ox_green", "ox_orange", "ox_teal", "ox_cream"]
PATCH = ["rust", "hull2", "bare", "olive", "plum", "hullpale", "rustdk"]
BULBS = ["rustmoon_lit", "cyan_lit", "rustmoon_lit", "wlit"]
CW, CH, CL, CL40 = 2.44, 2.59, 6.06, 12.19          # a 20 ft and a 40 ft box (the shacks' containers are buildings, not cargo)


def flat(pts, z, t=0.01, slot="rustmoon", ink=0.0):
    """a flat shape [(x, y)] on a face at z (facing +z), t thick: paint (a jaw's tooth, a patch)"""
    n = len(pts)
    v = [(x, y, z) for x, y in pts] + [(x, y, z + t) for x, y in pts]
    f = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    put(slot, ink, (v, f))


def jaw(cx, cy, z, w, h, n=5, slot="rustmoon", t=0.01):
    """the clan's mark: a jaw, n teeth hanging from above and n - 1 standing from below, w wide, h tall, on a +z face"""
    tw = w / n
    for i in range(n):
        x0 = cx - w / 2 + i * tw
        flat([(x0, cy + h / 2), (x0 + tw * 0.5, cy - h * 0.08), (x0 + tw, cy + h / 2)], z, t, slot)
    for i in range(n - 1):
        x0 = cx - w / 2 + (i + 0.5) * tw
        flat([(x0, cy - h / 2), (x0 + tw, cy - h / 2), (x0 + tw * 0.5, cy + h * 0.08)], z, t, slot)


def barrel(x, z, slot="rust", lying=False):
    if lying:
        put(slot, 0.03, cyl(x, 0.45, z, 0.45, 1.1, 10, rot=(PI / 2, 0, 0)))
        put("dark", 0.0, cyl(x, 0.45, z, 0.47, 0.06, 10, rot=(PI / 2, 0, 0)))
    else:
        put(slot, 0.03, cyl(x, 0.55, z, 0.45, 1.1, 10))
        for y in (0.3, 0.8):
            put("dark", 0.0, cyl(x, y, z, 0.465, 0.06, 10))
        kcyl(x, z, 0.45, 0, 1.1)


def fire(x, y, z, s=1.0):
    """a fire: in the game a `fire` mark (its flicker, s its size), in the drafts a glowing cone"""
    if BUILD[0]:
        with at(x, z):
            mark("fire", y, s=s)
        return
    put("fire", 0.0, cyl(x, y + 0.75 * s, z, 0.8 * s, 1.5 * s, 6, rt=0.0))


def burn_barrel(x, z):
    """a barrel burning scrap: its fire is the game's (a flicker)"""
    barrel(x, z, "rustdk")
    fire(x, 1.05, z, 0.4)


def post_lamp(x, z, h=4.5, slot="wlit"):
    """a girder offcut with a caged lamp on an arm toward +z"""
    put("steel", 0.02, bx(x - 0.09, 0, z - 0.09, x + 0.09, h, z + 0.09))
    kbox(x - 0.09, 0, z - 0.09, x + 0.09, h, z + 0.09)
    put("steel", 0.0, strut((x, h - 0.1, z), (x, h - 0.1, z + 0.7), 0.04, 4))
    put("dark", 0.02, cyl(x, h - 0.23, z + 0.7, 0.16, 0.2, 8))
    put(slot, 0.0, ball(x, h - 0.4, z + 0.7, 0.15, 8, 6))


def light_string(pts, h=5.0, sag=1.2, n=6, poles=True):
    """bulbs on a sagging wire between poles at [(x, z)]: the den's green and cyan lights"""
    k = 0
    for i, (x, z) in enumerate(pts):
        if poles:
            put("dark", 0.02, cyl(x, h / 2, z, 0.1, h, 6, rt=0.07))
            put("dark", 0.0, cyl(x, 0.1, z, 0.25, 0.2, 6))
            kcyl(x, z, 0.1, 0, h)
        if i == 0:
            continue
        ax, az = pts[i - 1]
        prev = (ax, h, az)
        for j in range(1, n + 1):
            t = j / n
            p = (ax + (x - ax) * t, h - sag * 4 * t * (1 - t), az + (z - az) * t)
            put("dark", 0.0, strut(prev, p, 0.02, 3))
            if j < n:
                put(BULBS[k % len(BULBS)], 0.0, ball(p[0], p[1] - 0.14, p[2], 0.16, 6, 4))
                k += 1
            prev = p


def heap(R, H, n, seed):
    """a junk heap: a mound of crushed scrap with wreckage lying on it (outpost_kit scrap_heap's mix)"""
    rr = random.Random(seed).random
    top = R * 0.22
    put("khaki", 0.06, cyl(0, H / 2 - 0.05, 0, R, H, 20, rt=top))
    kring(R, top, -0.05, H - 0.05, n=12)                                   # the mound: its slope as slabs, its top
    kcyl(0, 0, top, H - 0.45, H - 0.05)
    hh = lambda r: H if r < top else H * (R - r) / (R - top)
    for _ in range(n):
        r = math.sqrt(rr()) * R * 0.9
        a = rr() * TAU
        x, z = math.sin(a) * r, math.cos(a) * r
        y = hh(r) - 0.2
        scrap_piece(x, y, z, rr)


def scrap_piece(x, y, z, rr, kinds=6):
    """one piece of wreckage half sunk at (x, y, z), turned at random: a crushed box, a bent hull section, a tyre, a bar, a
    sheet of plate, a tank (kinds: the first n of them)"""
    rot = ((rr() - 0.5) * 1.2, rr() * TAU, (rr() - 0.5) * 1.2)
    slot = PATCH[int(rr() * len(PATCH))]
    kind = int(rr() * kinds)
    if kind == 0:
        put(slot, 0.05, box(x, y + 0.3, z, 1.8 + rr() * 2.5, 1.1 + rr() * 1.2, 1.4 + rr(), rot))
    elif kind == 1:
        rad = 1 + rr()
        put(slot, 0.05, xf(sector([(rad - 0.12, -1.4), (rad, -1.4), (rad, 1.4), (rad - 0.12, 1.4)], 0, PI, 8), (x, y + 0.4, z), rot))
    elif kind == 2:
        put("tire", 0.05, xf(torus(0.85, 0.36, 12, 6), (x, y + 0.3, z), rot))
    elif kind == 3:
        put("steel", 0.03, xf(cylinder(0.12, 0.12, 3 + rr() * 3, 5)[:2], (x, y + 0.2, z), (rot[0] * 0.6, rot[1], rot[2])))
    elif kind == 4:
        put(slot, 0.05, box(x, y + 0.2, z, 2.4, 0.16, 1.6, rot))
    else:
        put(slot, 0.05, xf(cylinder(0.45, 0.45, 1.1, 8)[:2], (x, y + 0.4, z), rot))


def clutter(seed):
    """junk dropped between the shacks, in about 3 m round the frame's origin: barrels standing and lying, tyres, a sheet of
    plate on the ground"""
    rr = random.Random(seed).random
    for i in range(3 + int(rr() * 3)):
        a, d = rr() * TAU, 0.6 + rr() * 2.2
        x, z = math.cos(a) * d, math.sin(a) * d
        k = int(rr() * 4)
        if k == 0:
            barrel(x, z, PATCH[int(rr() * len(PATCH))])
        elif k == 1:
            with at(x, z, rr() * TAU):
                barrel(0, 0, PATCH[int(rr() * len(PATCH))], lying=True)
        elif k == 2:
            put("tire", 0.04, xf(torus(0.75, 0.3, 12, 6), (x, 0.28, z), (0, rr() * TAU, 0)))   # (2 cm into the ground)
        else:
            put(PATCH[int(rr() * len(PATCH))], 0.03, box(x, 0.05, z, 1.6 + rr() * 1.4, 0.1, 1.0 + rr(), (0, rr() * TAU, 0)))


def campfire():
    """a fire pit: a ring of rocks round a steel firebox; the flame is the game's (fire())"""
    for i in range(8):
        a = i / 8 * TAU
        put("slate", 0.03, ball(math.cos(a) * 1.9, 0.25, math.sin(a) * 1.9, 0.5, 6, 4, (1.0, 0.7, 1.0)))
    put("steel", 0.03, cyl(0, 0.25, 0, 1.0, 0.5, 10, rt=1.2))
    fire(0, 0.45, 0)


def ladder_up(x, z, y0, y1, yaw=0.0, w=0.46):
    """a steel ladder from y0 to y1 at (x, z), its rungs across the frame's x turned by yaw"""
    with at(x, z, yaw):
        for sx in (-w / 2, w / 2):
            put("steel", 0.0, strut((sx, y0, 0), (sx, y1 + 1.0, 0), 0.035, 4))
        y = y0 + 0.3
        while y < y1:
            put("steel", 0.0, strut((-w / 2, y, 0), (w / 2, y, 0), 0.022, 4))
            y += 0.33


def stair(x0, x1, z0, y0, z1, y1, slot="steel"):
    """a steel stair from (z0, y0) up to (z1, y1), x0 to x1 wide: two stringers, treads, a rail each side"""
    n = max(2, round(abs(y1 - y0) / 0.22))
    for sx in (x0, x1):
        put(slot, 0.02, strut((sx, y0, z0), (sx, y1, z1), 0.06, 4))
    for i in range(1, n):
        t = i / n
        y, z = y0 + (y1 - y0) * t, z0 + (z1 - z0) * t
        put("dark", 0.0, bx(x0, y - 0.04, z - 0.14, x1, y + 0.02, z + 0.14))
    for sx in (x0, x1):
        rail("steel", [(sx, y0, z0), (sx, y1, z1)], every=2.5)
    if z0 < z1:
        kslope(x0, x1, z0, y0, z1, y1, 0.3)
    else:
        kslope(x0, x1, z1, y1, z0, y0, 0.3)


# =====================================================================================================================
# DRAFT A, "Boneyard": built from wrecks

def hull_geo(r, t, x0, x1, a0, a1, seg, yc, rr_=0.0):
    """a hull's shell, its axis along x at height yc: a0, a1 round from straight down (0) toward +z (pi/2) and up (pi)"""
    return xf(sector([(r - t, x0), (r + rr_, x0), (r + rr_, x1), (r - t, x1)], a0, a1, seg), (0, yc, 0), (0, 0, -PI / 2))


def hull_patches(r, yc, x0, x1, a0, a1, n, seed, frames=()):
    """plates of other colours on a hull's outside, 6 mm proud (paint: no ink of their own), clear of its frame rings"""
    rr = random.Random(seed).random
    for _ in range(n):
        xa = x0 + rr() * (x1 - x0 - 3)
        w = 1.5 + rr() * 2.5
        for xf_ in sorted(frames):
            if xa - 0.35 < xf_ < xa + w + 0.35:
                xa, w = (xf_ + 0.35, min(w, x1 - xf_ - 0.4)) if xf_ - xa < w / 2 else (xa, xf_ - 0.35 - xa)
        if w < 0.8 or any(xa - 0.35 < xf_ < xa + w + 0.35 for xf_ in frames):
            continue
        aa = a0 + rr() * (a1 - a0 - 0.3)
        put(PATCH[int(rr() * len(PATCH))], 0.0, hull_geo(r + 0.006, 0.006, xa, xa + w, aa, aa + 0.15 + rr() * 0.25, 3, yc))


BERM = [None]        # the last wreck_berm's bounds in its frame (x0, z0, x1, z1), for the layout check
PROF = [(0.0, 1.0), (0.3, 0.97), (0.65, 0.78), (1.0, 0.45), (1.35, 0.14), (1.55, 0.0)]   # the bank's face: (out, up) / its height
PROF_COL = [(0.0, 1.0), (0.45, 0.89), (1.1, 0.36), (1.55, 0.0)]                         # ... and its colliders' (within 0.05 of it)


def wreck_berm(L, r, yc, H, seed, gaps=(), bow=False):
    """Regolith banked against a wreck's flanks, pushed up where it ploughed in (spoil: dug, so darker than the ground). The
    wreck's keel is along x, bow +x, its axis at yc. The bank stands about H against the shell (rising and falling along it),
    with a rounded shoulder and a slope of about 32 deg (PROF) out to the toe, sunk 0.2 below the ground; scrap is half buried
    in it. Each flank runs from the stern to past the bow's shoulder, tapering out at its ends and either side of each gap
    (x0, x1) on the +z flank (an opening); with bow, it wraps round the bow and heaps higher there."""
    rr = random.Random(seed).random
    ph = [rr() * TAU for _ in range(4)]
    lump = lambda s: 0.82 + 0.12 * math.sin(s / 5.3 + ph[0]) + 0.08 * math.sin(s / 2.1 + ph[1]) + 0.05 * math.sin(s / 1.1 + ph[2])

    def R(x):                                            # the hull's radius at x (the bow a ball 0.75 long in x)
        return r if x <= L / 2 else math.sqrt(max(r * r - ((x - L / 2) / 0.75) ** 2, 0.0))

    def flank(x, sg):                                    # outline at height h, outward normal
        return lambda h: (x, sg * math.sqrt(max(R(x) ** 2 - (h - yc) ** 2, 0.0))), (0.0, sg)

    def nose(f):
        nx, nz = math.cos(f) / 0.75, math.sin(f)
        n = math.hypot(nx, nz)
        c = lambda h: math.sqrt(max(r * r - (h - yc) ** 2, 0.0))
        return lambda h: (L / 2 + 0.75 * c(h) * math.cos(f), c(h) * math.sin(f)), (nx / n, nz / n)

    xa, xb = -L / 2 + 0.6, L / 2 + (0.0 if bow else 0.75 * math.sqrt(max(r * r - yc * yc, 0)) - 0.6)
    xs = lambda a, b: [a + (b - a) * i / max(1, round(abs(b - a) / 1.8)) for i in range(max(1, round(abs(b - a) / 1.8)) + 1)]
    edges = [xa] + [v for g in sorted(gaps) for v in g] + [xb]
    spans = [(edges[i], edges[i + 1]) for i in range(0, len(edges), 2)]           # the +z flank's runs, stern to bow
    back = [flank(x, -1) for x in xs(xa, xb)]
    if bow:                                              # one run: the -z flank, round the bow, the +z flank's last span back
        noses = [nose(f) for f in [-PI / 2 + PI * i / 14 for i in range(1, 14)]]
        runs = [back + noses + [flank(x, 1) for x in xs(spans[-1][1], spans[-1][0])]]
        runs += [[flank(x, 1) for x in xs(*sp)] for sp in spans[:-1]]
    else:
        runs = [back] + [[flank(x, 1) for x in xs(*sp)] for sp in spans]
    bx0 = bz0 = 1e9
    bx1 = bz1 = -1e9
    for run in runs:
        s, prev, secs = 0.0, None, []
        for k, (ol, nrm) in enumerate(run):
            p = ol(0.0)
            if prev:
                s += math.hypot(p[0] - prev[0], p[1] - prev[1])
            prev = p
            secs.append((ol, nrm, s, p))
        tot = s
        verts, faces, hbs = [], [], []
        for ol, nrm, s, p in secs:
            hb = H * lump(s + seed * 7)
            if bow and p[0] > L / 2 - 4:
                hb *= 1.0 + 0.35 * min(1.0, (p[0] - L / 2 + 4) / 6)
            end = min(s, tot - s)
            hb *= 0.1 + 0.9 * (lambda t: t * t * (3 - 2 * t))(min(1.0, end / 8.0))
            nx, nz = nrm
            o = lambda h, d: (ol(h)[0] + nx * d, h, ol(h)[1] + nz * d)
            j = 1.0 + 0.1 * math.sin(s / 3.7 + ph[3])                     # (its reach, varying smoothly along it)
            hbs.append((hb, j))
            ring = [o(-0.2, -0.45)] + [o(hb * k / 4, -0.14) for k in range(5)]
            top = ol(hb)
            out = lambda d, h: (top[0] + nx * d * j, h, top[1] + nz * d * j)
            ring += [out(u * hb, h * hb) for u, h in PROF[1:]] + [out(PROF[-1][0] * hb + 0.4, -0.2)]
            verts += ring
            for v in ring:
                bx0, bx1, bz0, bz1 = min(bx0, v[0]), max(bx1, v[0]), min(bz0, v[2]), max(bz1, v[2])
        K = 12
        n = len(secs)
        for i in range(n - 1):
            for k in range(K):
                a, b = i * K + k, i * K + (k + 1) % K
                faces.append((a, b, b + K, a + K))
        for i0, flip in ((0, False), ((n - 1) * K, True)):          # the end caps, fanned from their middle
            c = len(verts)
            verts.append(tuple(sum(verts[i0 + k][q] for k in range(K)) / K for q in range(3)))
            for k in range(K):
                f = (c, i0 + (k + 1) % K, i0 + k)
                faces.append(f[::-1] if flip else f)
        if _berm_outward(verts, faces) < 0:
            faces = [f[::-1] for f in faces]
        put("spoil", 0.08, (verts, faces), sharp=1.2)
        tops = [ol(hb) for (ol, nrm, s, p), (hb, j) in zip(secs, hbs)]
        # its colliders: three slabs down its face (PROF_COL: within about 0.2 m of it), in strips along the bank: a strip
        # per pair of sections, split where its height changes fast (the tapers: a slab can't lean along the bank) and
        # merged where it hardly changes (up to 6 m), each at its middle's height
        lerp = lambda a, b, t: a + (b - a) * t
        strips = []                                                           # (from, to, height, reach, normal)
        for i in range(n - 1):
            (h0, j0), (h1, j1) = hbs[i], hbs[i + 1]
            nrm = secs[i][1] if secs[i][1] == secs[i + 1][1] else (secs[i][1][0] + secs[i + 1][1][0], secs[i][1][1] + secs[i + 1][1][1])
            m = max(1, math.ceil(abs(h1 - h0) / 0.3))
            for q in range(m):
                t0, t1 = q / m, (q + 1) / m
                strips.append(((lerp(tops[i][0], tops[i + 1][0], t0), lerp(tops[i][1], tops[i + 1][1], t0)),
                               (lerp(tops[i][0], tops[i + 1][0], t1), lerp(tops[i][1], tops[i + 1][1], t1)),
                               (lerp(h0, h1, t0), lerp(h0, h1, t1)), lerp(j0, j1, (t0 + t1) / 2), nrm))
        merged = []
        for st in strips:
            if merged:
                pa, pb, (lo, hi), jj, nn = merged[-1]
                lo2, hi2 = min(lo, *st[2]), max(hi, *st[2])
                if nn == st[4] and hi2 - lo2 < 0.3 and math.dist(pa, st[1]) < 6.0:
                    merged[-1] = (pa, st[1], (lo2, hi2), (jj + st[3]) / 2, nn)
                    continue
            merged.append((st[0], st[1], (min(st[2]), max(st[2])), st[3], st[4]))
        for pa, pb, (lo, hi), j, (nx, nz) in merged:
            hb = (lo + hi) / 2
            if hb < 0.45:
                continue
            w = math.dist(pa, pb) + 0.1
            with at((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2, math.atan2(nx, nz)):
                for (ua, va), (ub, vb) in zip(PROF_COL, PROF_COL[1:]):
                    kslope(-w / 2, w / 2, ua * hb * j, va * hb, ub * hb * j, vb * hb, 0.8)
        for (ol, nrm, s, p), (hb, j) in list(zip(secs, hbs))[1:-1]:       # scrap in the bank, sunk 0.45 under its face
            for _ in range(int(rr() * 1.8) if hb > 1.0 else 0):
                top = ol(hb)
                u = 0.3 + rr() * 0.9
                y = hb * next(h0 + (h1 - h0) * (u - u0) / (u1 - u0) for (u0, h0), (u1, h1) in zip(PROF, PROF[1:]) if u <= u1)
                scrap_piece(top[0] + nrm[0] * u * hb * j, y - 0.45, top[1] + nrm[1] * u * hb * j, rr, 5)
    BERM[0] = (bx0, bz0, bx1, bz1)


def _berm_outward(verts, faces):
    """the signed volume of a closed mesh: > 0 when its faces wind outward"""
    v = 0.0
    for f in faces:
        a = verts[f[0]]
        for i in range(1, len(f) - 1):
            b, c = verts[f[i]], verts[f[i + 1]]
            v += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0]))
    return v


def wreck(L, r=7.0, sink=0.72, opened=True, bridge=True, seed=1, slot="hull", berm=3.9, bow=True):
    """a gutted bulk freighter lying on the ground, its keel along x (bow +x), sunk to sink * r at its axis: the shell, a
    crumpled bow, the stern bulkhead with three engine bells, ribs bared where its +z flank is torn open (opened), a
    wheelhouse on its back toward the stern (bridge); regolith banked along its flanks to berm (wreck_berm; with bow, round
    the bow too). Returns the axis height."""
    yc = r * sink
    xo0, xo1 = -L * 0.3, L * 0.25
    A0, A1 = math.radians(42), math.radians(140)
    put(slot, 0.12, hull_geo(r, 0.3, -L / 2, xo0, 0, TAU, 28, yc))
    put(slot, 0.12, hull_geo(r, 0.3, xo1, L / 2, 0, TAU, 28, yc))
    if opened:
        put(slot, 0.12, hull_geo(r, 0.3, xo0, xo1, A1, A0 + TAU, 22, yc))
        x = xo0 + 1.6
        while x < xo1 - 1.0:                                                  # the ribs across the opening
            put("hull", 0.05, hull_geo(r - 0.32, 0.28, x - 0.18, x + 0.18, A0 - 0.05, A1 + 0.05, 7, yc))
            x += 3.2
    else:
        put(slot, 0.12, hull_geo(r, 0.3, xo0, xo1, 0, TAU, 28, yc))
    FR = (xo0, xo1, -L / 2 + 0.3, (-L / 2 + xo0) / 2 + 1.0, (xo1 + L / 2) / 2)
    hull_patches(r, yc, -L / 2, L / 2, math.radians(145), math.radians(290), int(L / 2.5), seed, FR)
    hull_patches(r, yc, -L / 2, (xo0 if opened else L / 2), math.radians(50), math.radians(140), 3, seed + 1, FR)
    hull_patches(r, yc, (xo1 if opened else -L / 2), L / 2, math.radians(50), math.radians(140), 3, seed + 2, FR)
    if opened:                                                                # torn plate hanging over the opening
        rr = random.Random(seed + 9).random
        x = xo0
        while x < xo1:
            w = 0.9 + rr() * 1.6
            dt = 0.06 + rr() * 0.22
            put(slot, 0.06, hull_geo(r, 0.3, x, min(x + w, xo1), A1 - dt, A1, 3, yc))
            x += w + rr() * 1.2
        for xe, sg in ((xo0, 1), (xo1, -1)):
            for i in range(3):
                a = A0 + 0.2 + rr() * (A1 - A0 - 0.6)
                put(slot, 0.06, hull_geo(r, 0.3, min(xe, xe + sg * (0.6 + rr() * 1.4)), max(xe, xe + sg * (0.6 + rr() * 1.4)), a, a + 0.12 + rr() * 0.2, 3, yc))
    for xr in FR:                                       # the frames at the section joints
        put("dark", 0.04, hull_geo(r + 0.12, 0.2, xr - 0.2, xr + 0.2, 0, TAU, 28, yc))
    put(slot, 0.12, ball(L / 2, yc, 0, r, 14, 9, (0.75, 1.0, 1.0)))         # the bow
    put("dark", 0.06, cyl(-L / 2 + 0.15, yc, 0, r - 0.05, 0.3, 28, rot=(0, 0, PI / 2)))   # the stern's bulkhead
    for z, y in ((-2.6, yc + 1.2), (2.6, yc + 1.2), (0, yc - 2.0)):
        if y - 1.6 > 0:
            put("steel", 0.05, cyl(-L / 2 - 1.2, y, z, 0.9, 2.4, 12, rt=1.6, rot=(0, 0, PI / 2)))
            for k in range(2):                                                # its collider: two lying drums
                with at(-L / 2 - 0.6 - k * 1.2, z, PI / 2):
                    khcyl(0, y, 0, 1.075 + k * 0.35, 1.2)
            put("dark", 0.0, cyl(-L / 2 - 2.3, y, z, 1.54, 0.06, 12, rot=(0, 0, PI / 2)))
    if bridge:
        xb = -L / 2 + 4
        ys = yc + math.sqrt(r * r - 3.4 ** 2) - 0.3
        put("hullpale", 0.08, bx(xb, ys, -3.4, xb + 7, yc + r + 2.6, 3.4))
        put("roof", 0.06, bx(xb - 0.4, yc + r + 2.6, -3.8, xb + 7.6, yc + r + 2.95, 3.8))
        band(rect(xb, -3.4, xb + 7, 3.4), rect(xb, -3.4, xb + 7, 3.4), yc + r + 1.0, yc + r + 2.0, "wlit", 0.006)
        put("dark", 0.02, cyl(xb + 2, yc + r + 5.0, 0, 0.1, 4.2, 6, rt=0.06))
        put("redlamp", 0.0, ball(xb + 2, yc + r + 7.2, 0, 0.22, 8, 6))
        put("steel", 0.03, strut((xb + 4.5, yc + r + 2.95, 1.6), (xb + 4.5, yc + r + 4.1, 1.6), 0.06, 4))
        put("light", 0.03, xf(sector([(0.05, -0.04), (1.1, -0.04), (1.1, 0.04), (0.05, 0.04)], 0, TAU, 10), (xb + 4.5, yc + r + 4.2, 1.6), (0.5, 0, 0.3)))
    if berm:
        wreck_berm(L, r, yc, berm, seed + 31, ((xo0 - 0.3, xo1 + 0.3),) if opened else (), bow)
    wreck_cols(L, r, yc, xo0, xo1, A0, A1, opened, bridge)
    return yc


def wreck_cols(L, r, yc, xo0, xo1, A0, A1, opened, bridge):
    """a wreck's colliders: its tube lying along x (open between xo0 and xo1: the shell over the top and down the back as
    slabs, a slab per rib across the opening), the bow in slices, the wheelhouse"""
    def tube(xa, xb):
        with at((xa + xb) / 2, 0, PI / 2):
            khcyl(0, yc, 0, r, xb - xa)

    def arc(a0, a1, rad, n):                                  # (the frame turned so its z is the hull's x: points (-z, y))
        return [(-rad * math.sin(a0 + (a1 - a0) * i / n), yc - rad * math.cos(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    if opened:
        tube(-L / 2, xo0)
        tube(xo1, L / 2)
        with at(0, 0, PI / 2):
            kprofile(arc(A1, math.acos(-yc / r) + PI, r, 14), xo0, xo1, 0.5)     # (down to the ground at the back)
            x = xo0 + 1.6
            while x < xo1 - 1.0:
                kprofile(arc(A0, A1, r - 0.04, 5), x - 0.18, x + 0.18, 0.3)
                x += 3.2
    else:
        tube(-L / 2, L / 2)
    n = 4
    for i in range(n):                                        # the bow: a ball 0.75 r long, in slices
        x0, x1 = L / 2 + 0.75 * r * i / n, L / 2 + 0.75 * r * (i + 1) / n
        rs = math.sqrt(max(r * r - (((x0 + x1) / 2 - L / 2) / 0.75) ** 2, 0.0))
        with at((x0 + x1) / 2, 0, PI / 2):
            khcyl(0, yc, 0, rs, x1 - x0)
    if bridge:
        xb = -L / 2 + 4
        kbox(xb, yc + r - 1.0, -3.4, xb + 7, yc + r + 2.6, 3.4)
        kbox(xb - 0.4, yc + r + 2.6, -3.8, xb + 7.6, yc + r + 2.95, 3.8)


def hall_a(liv="rustmoon", L=40.0, r=7.0):
    """The den's hall: a wreck (wreck()) with its yard flank open from the ground to 10 m, a deck inside at 0.4, three
    container rooms along the back with a railed gallery on them and a stair up, the clan's lit jaw over the gallery; a
    plate awning out in front on posts, a light string under its edge, lamps, barrels. Front (+z) the opening."""
    yc = wreck(L, r, seed=3)
    xo0, xo1 = -L * 0.3, L * 0.25
    put("bare", 0.04, bx(xo0 + 0.3, 0, -4.4, xo1 - 0.3, 0.4, 4.6))                # the deck
    for i, x in enumerate((xo0 + 4.0, xo0 + 10.5, xo0 + 17.0)):                    # rooms: boxes along the back
        with at(x, -3.0, 0, 0.4):
            cbody(OX[(i * 3) % len(OX)], posts=True)
            cdoor(-1.2, 0, CW / 2)
            cwin(1.4, 1.2, CW / 2, 1.2, 0.8)
    gx0, gx1 = xo0 + 0.6, xo0 + 20.3
    put("dark", 0.03, bx(gx0, 0.4 + CH, -4.3, gx1, 0.4 + CH + 0.12, -0.8))          # the gallery on the rooms
    kbox(gx0, 0.4 + CH, -4.3, gx1, 0.4 + CH + 0.12, -0.8)
    rail("steel", [(gx1 - 1.25, 0.52 + CH, -0.85), (gx0, 0.52 + CH, -0.85)])
    rail("steel", [(gx1, 0.52 + CH, -0.85), (gx1, 0.52 + CH, -4.2)])
    with at(gx1 - 0.6, 0, 0):                                                    # the stair up onto the gallery's end
        stair(-0.6, 0.6, 3.2, 0.4, -0.8, 0.52 + CH)
    with at(xo0 + 10.5, -5.15, 0, 0):                                             # the clan's jaw, hung from the shell
        put("dark", 0.04, bx(-4, 5.2, 0, 4, 7.6, 0.2))
        kbox(-4, 5.2, 0, 4, 7.6, 0.2)
        jaw(0, 6.4, 0.2, 6.6, 1.8, 6, "rustmoon_lit")
        for sx in (-3, 3):
            put("steel", 0.0, strut((sx, 7.6, 0.05), (sx, yc + math.sqrt((r - 0.3) ** 2 - 5.15 ** 2) - 0.05, 0.05), 0.05, 4))
    # the awning: corrugated plate on two rows of posts, out from the hull's flank over the yard
    ax0, ax1, z0, z1 = -9.0, 7.0, 7.1, 12.0
    put("bare", 0.06, xf(extrude([(z0, 4.0), (z1, 3.5), (z1, 3.66), (z0, 4.16)], ax1 - ax0, "x")[:2], ((ax0 + ax1) / 2, 0, 0)))
    kslope(ax0, ax1, z0, 4.16, z1, 3.66, 0.16)
    for i in range(9):
        x = ax0 + 0.6 + i * (ax1 - ax0 - 1.2) / 8
        put("dark", 0.0, xf(extrude([(z0, 4.16), (z1, 3.66), (z1, 3.666), (z0, 4.166)], 0.14, "x")[:2], (x, 0, 0)))
    for x in (ax0 + 0.4, (ax0 + ax1) / 2, ax1 - 0.4):
        for z in (z0 + 0.3, z1 - 0.3):
            put("steel", 0.03, bx(x - 0.1, 0, z - 0.1, x + 0.1, 4.0 - (z - z0) / (z1 - z0) * 0.5 - 0.2, z + 0.1))
            kbox(x - 0.1, 0, z - 0.1, x + 0.1, 4.0 - (z - z0) / (z1 - z0) * 0.5 - 0.2, z + 0.1)
        put("steel", 0.0, xf(extrude([(z0 + 0.1, 3.8), (z1 - 0.1, 3.3), (z1 - 0.1, 3.5), (z0 + 0.1, 4.0)], 0.16, "x")[:2], (x, 0, 0)))
    light_string([(ax0 + 0.4, z1 - 0.15), (ax1 - 0.4, z1 - 0.15)], h=3.3, sag=0.4, n=10, poles=False)
    for x in (-11.0, 9.5):
        post_lamp(x, 13.5)
    for x, z in ((-10.6, 8.4), (-10.9, 9.7), (8.6, 8.0)):
        barrel(x, z, "ox_orange" if x > 0 else "rust")
    return yc


_GRIME = random.Random(7)


def cbody(slot, ln=CL, y0=0.0, ink=0.05, posts=True):
    """a container's shell as a building, long along x, its doors at -x: the box, rust and patches painted on its long
    faces, dark corner posts, the lock bars"""
    put(slot, ink, bx(-ln / 2, y0, -CW / 2, ln / 2, y0 + CH, CW / 2))
    kbox(-ln / 2, y0, -CW / 2, ln / 2, y0 + CH, CW / 2)
    rr = _GRIME.random
    for sz in (-1, 1):
        if rr() < 0.7:
            pw, ph = 0.8 + rr() * 1.8, 0.5 + rr() * 1.4
            px = (rr() - 0.5) * (ln - pw - 0.6)
            py = y0 + 0.15 + rr() * (CH - ph - 0.3)
            put(("rust", "rustdk", "bare", "hull2")[int(rr() * 4)], 0.0, bx(px - pw / 2, py, sz * CW / 2, px + pw / 2, py + ph, sz * (CW / 2 + 0.005)))
    if posts:
        for sx in (-1, 1):
            for sz in (-1, 1):
                put("dark", 0.02, bx(sx * (ln / 2 - 0.14), y0 - 0.01, sz * (CW / 2 - 0.14), sx * (ln / 2 + 0.02), y0 + CH + 0.02, sz * (CW / 2 + 0.02)))
        for z in (-0.45, 0.45):
            put("steel", 0.0, strut((-ln / 2 - 0.03, y0 + 0.15, z), (-ln / 2 - 0.03, y0 + CH - 0.15, z), 0.03, 4))


def cdoor(x, y0, zf, slot="dark"):
    """a door cut in a +z face at zf: a steel frame plate, the leaf on it, its wheel"""
    put("steel", 0.02, bx(x - 0.55, y0, zf, x + 0.55, y0 + 2.15, zf + 0.04))
    put(slot, 0.0, bx(x - 0.43, y0 + 0.05, zf + 0.04, x + 0.43, y0 + 2.03, zf + 0.045))
    put("steel", 0.0, xf(torus(0.14, 0.025, 8, 4), (x + 0.2, y0 + 1.1, zf + 0.07), (PI / 2, 0, 0)))


def cwin(x, y, zf, w=1.2, h=0.8, lit="wlit"):
    """a window cut in a +z face: a steel frame plate, the lit pane, two bars"""
    put("steel", 0.02, bx(x - w / 2 - 0.1, y - h / 2 - 0.1, zf, x + w / 2 + 0.1, y + h / 2 + 0.1, zf + 0.04))
    put(lit, 0.0, bx(x - w / 2, y - h / 2, zf + 0.04, x + w / 2, y + h / 2, zf + 0.045))
    for sx in (-w / 6, w / 6):
        put("dark", 0.0, bx(x + sx - 0.025, y - h / 2, zf + 0.045, x + sx + 0.025, y + h / 2, zf + 0.07))


def porthole(x, y, zf, r=0.42):
    put("steel", 0.02, xf(torus(r, 0.07, 14, 4), (x, y, zf + 0.04), (PI / 2, 0, 0)))
    put("wlit", 0.0, disc(x, y, zf + 0.012, r, 0.02, 0, 14))


def hatch(x, y0, zf):
    """a ship's oval hatch for a door: the coaming, the leaf, its wheel"""
    put("steel", 0.03, xf(cylinder(0.62, 0.62, 0.1, 14)[:2], (x, y0 + 1.05, zf + 0.05), (PI / 2, 0, 0), (1.0, 1.0, 1.75)))
    put("dark", 0.0, xf(cylinder(0.5, 0.5, 0.02, 14)[:2], (x, y0 + 1.05, zf + 0.105), (PI / 2, 0, 0), (1.0, 1.0, 1.75)))
    put("steel", 0.0, xf(torus(0.2, 0.03, 10, 4), (x, y0 + 1.1, zf + 0.15), (PI / 2, 0, 0)))


def shack_a(w=6.0, d=5.0, h=3.6, slot="hull2", seed=1, awning=True, mark=True):
    """A plate shack: a box of hull plating on a girder frame, a mono-pitch plate roof falling to the back, patches of other
    plate, a ship's hatch for a door, a porthole, a scrubber stack and a whip antenna; an awning on two posts over the door,
    barrels at its side."""
    rr = random.Random(seed).random
    hb = h - d * 0.2
    put(slot, 0.06, extrude([(-d / 2, 0), (d / 2, 0), (d / 2, h), (-d / 2, hb)], w, "x"))
    kbox(-w / 2, 0, -d / 2, w / 2, hb, d / 2)
    for sx in (-1, 1):                                                            # the girder corners
        for sz in (-1, 1):
            put("steel", 0.02, bx(sx * w / 2 - 0.1, 0, sz * d / 2 - 0.1, sx * w / 2 + 0.1, (h if sz > 0 else hb) - 0.02, sz * d / 2 + 0.1))
    o = 0.4
    yl = lambda z: hb + (z + d / 2) * (h - hb) / d
    put("bare", 0.05, xf(extrude([(-d / 2 - o, yl(-d / 2 - o) - 0.02), (d / 2 + o, yl(d / 2 + o) - 0.02), (d / 2 + o, yl(d / 2 + o) + 0.14),
                                  (-d / 2 - o, yl(-d / 2 - o) + 0.14)], w + 2 * o, "x")[:2], (0, 0, 0)))
    kslope(-w / 2 - o, w / 2 + o, -d / 2 - o, yl(-d / 2 - o) + 0.14, d / 2 + o, yl(d / 2 + o) + 0.14, h - hb + 0.4)   # (down past the eave)
    with at(0, -d / 2, PI):                                                      # patches: the back and the -x side
        for i in range(2):
            pw, ph = 1.0 + rr() * 1.6, 0.8 + rr() * 0.8
            px = (i - 0.5) * (w / 2) + (rr() - 0.5) * 0.6
            put(PATCH[int(rr() * len(PATCH))], 0.02, bx(px - pw / 2, 0.3 + rr() * 0.5, 0, px + pw / 2, min(0.3 + rr() * 0.5 + ph, hb - 0.3), 0.05))
    with at(-w / 2, 0, -PI / 2):
        pd = 1.2 + rr() * 1.4
        pz = (rr() - 0.5) * (d - pd - 0.6)
        put(PATCH[int(rr() * len(PATCH))], 0.02, bx(pz - pd / 2, 0.4, 0, pz + pd / 2, min(1.4 + rr(), hb - 0.3), 0.05))
    hatch(-w / 4, 0, d / 2)
    porthole(w / 4, h * 0.55, d / 2)
    put(PATCH[int(rr() * len(PATCH))], 0.02, bx(w / 2 - 1.7, h * 0.55 + 0.6, d / 2, w / 2 - 0.25, h - 0.3, d / 2 + 0.05))
    ys = yl(-d / 4)
    put("steel", 0.02, cyl(w / 2 - 1.0, ys + 0.8, -d / 4, 0.18, 1.6, 8))             # the scrubber stack
    put("dark", 0.02, cyl(w / 2 - 1.0, ys + 1.7, -d / 4, 0.32, 0.25, 8))
    put("dark", 0.0, strut((-w / 2 + 0.6, yl(-d / 2 + 0.6), -d / 2 + 0.6), (-w / 2 + 0.6, yl(-d / 2 + 0.6) + 3.0, -d / 2 + 0.6), 0.03, 4))
    put("redlamp", 0.0, ball(-w / 2 + 0.6, yl(-d / 2 + 0.6) + 3.05, -d / 2 + 0.6, 0.07, 6, 4))
    if mark:
        with at(w / 2, 0, PI / 2):
            jaw(0, hb * 0.55, 0, min(d - 1.0, 2.6), 0.9, 4)
    if awning:
        ax = -w / 4
        put("olive", 0.04, xf(extrude([(d / 2 - 0.05, 2.55), (d / 2 + 2.2, 2.3), (d / 2 + 2.2, 2.4), (d / 2 - 0.05, 2.65)], 2.6, "x")[:2], (ax, 0, 0)))
        kslope(ax - 1.3, ax + 1.3, d / 2 - 0.05, 2.65, d / 2 + 2.2, 2.4, 0.12)
        for sx in (-1.15, 1.15):
            put("steel", 0.02, bx(ax + sx - 0.05, 0, d / 2 + 2.0, ax + sx + 0.05, 2.31, d / 2 + 2.1))
            kbox(ax + sx - 0.05, 0, d / 2 + 2.0, ax + sx + 0.05, 2.31, d / 2 + 2.1)
        put("wlit", 0.0, ball(ax, 2.3, d / 2 + 1.0, 0.12, 6, 4))
    barrel(w / 2 + 0.7, d / 2 + 0.6, "rust")
    barrel(w / 2 + 1.6, d / 2 + 1.2, "ox_blue")


def lookout_a(th=15.0):
    """The lookout: a freighter's wheelhouse on a girder trestle (5 m at the foot, 3.4 at the top, X-braced each bay), a
    railed deck round it, the searchlight on its roof, a ladder up the -z face, a beacon mast. Returns the light's foot."""
    w0, w1 = 2.5, 1.7
    leg = lambda sx, sz, y: (sx * (w0 + (w1 - w0) * y / th), y, sz * (w0 + (w1 - w0) * y / th))
    for sx in (-1, 1):
        for sz in (-1, 1):
            put("dark", 0.03, bx(sx * w0 - 0.5, 0, sz * w0 - 0.5, sx * w0 + 0.5, 0.4, sz * w0 + 0.5))
            put("rust", 0.03, strut(leg(sx, sz, 0.4), leg(sx, sz, th), 0.16, 4))
            for i in range(3):                                                    # its collider in three steps
                p = leg(sx, sz, 0.4 + (th - 0.4) * (i + 0.5) / 3)
                kcyl(p[0], p[2], 0.2, 0.4 + (th - 0.4) * i / 3, 0.4 + (th - 0.4) * (i + 1) / 3)
    n = 3
    for i in range(n):
        y0, y1 = 0.4 + (th - 0.4) * i / n, 0.4 + (th - 0.4) * (i + 1) / n
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            put("rustdk", 0.0, strut(leg(*a, y1), leg(*b, y1), 0.09, 4))
            put("rustdk", 0.0, strut(leg(*a, y0), leg(*b, y1), 0.06, 4))
            put("rustdk", 0.0, strut(leg(*b, y0), leg(*a, y1), 0.06, 4))
    put("dark", 0.05, bx(-2.8, th, -2.8, 2.8, th + 0.3, 2.8))
    kbox(-2.8, th, -2.8, 2.8, th + 0.3, 2.8)
    kbox(-1.8, th + 0.3, -1.7, 1.8, th + 2.6, 2.0)
    kbox(-2.1, th + 2.6, -2.0, 2.1, th + 2.85, 2.4)
    rail("steel", [(-0.5, th + 0.3, -2.7), (-2.7, th + 0.3, -2.7), (-2.7, th + 0.3, 2.7), (2.7, th + 0.3, 2.7), (2.7, th + 0.3, -2.7), (0.5, th + 0.3, -2.7)], every=1.8)
    # the wheelhouse: a raked window band facing +z and round the sides
    put("hullpale", 0.06, extrude([(-1.7, th + 0.3), (1.6, th + 0.3), (2.0, th + 2.6), (-1.7, th + 2.6)], 3.6, "x"))
    put("wlit", 0.0, extrude([(1.6 + 0.4 * 0.35, th + 0.3 + 2.3 * 0.35), (1.6 + 0.4 * 0.85, th + 0.3 + 2.3 * 0.85),
                              (1.6 + 0.4 * 0.85 + 0.01, th + 0.3 + 2.3 * 0.85), (1.6 + 0.4 * 0.35 + 0.01, th + 0.3 + 2.3 * 0.35)], 3.2, "x"))
    for sx in (-1, 1):
        with at(sx * 1.8, 0, sx * PI / 2):
            put("wlit", 0.0, bx(-1.2, th + 1.2, 0, 1.2, th + 2.1, 0.006))
    put("roof", 0.05, bx(-2.1, th + 2.6, -2.0, 2.1, th + 2.85, 2.4))
    with at(0, 2.4, 0):
        jaw(0, th + 2.72, 0.0, 2.6, 0.22, 7, "rustmoon_lit", 0.006)
    put("dark", 0.0, bx(-0.45, th + 0.3, -1.706, 0.45, th + 2.3, -1.7))
    ladder_up(0, -w0 - 0.35, 0, th, 0)
    for i in range(1, n + 1):                                                    # the ladder's stand-offs to the braces
        y = 0.4 + (th - 0.4) * i / n
        put("steel", 0.0, strut((0, y, -w0 - 0.35), (0, y, -(w0 + (w1 - w0) * y / th)), 0.03, 4))
    put("dark", 0.02, cyl(-1.5, th + 4.4, -1.4, 0.07, 3.1, 6, rt=0.05))
    put("redlamp", 0.0, ball(-1.5, th + 6.0, -1.4, 0.18, 8, 6))
    with at(0.4, 0.2, 0, th + 2.85):
        searchlight()
    return th + 2.85


def stockade_a(x0, x1, seed=1, h=3.6):
    """a stockade run along x (outside +z): hull plates of mixed colour on girder posts, their tops ragged, a spike on each"""
    rr = random.Random(seed).random
    n = max(1, round((x1 - x0) / 2.4))
    pw = (x1 - x0) / n
    for i in range(n):
        x = x0 + (i + 0.5) * pw
        hh = h + (rr() - 0.5) * 1.6
        put(PATCH[int(rr() * len(PATCH))], 0.04, box(x, hh / 2, 0, pw + 0.15, hh, 0.16, (0, 0, (rr() - 0.5) * 0.06)))
        kbox(x - pw / 2, 0, -0.08, x + pw / 2, hh, 0.08)
        if rr() < 0.35:                                                            # a second sheet over the seam
            put(PATCH[int(rr() * len(PATCH))], 0.03, box(x + pw / 2, 0.6 + hh * 0.3, 0.13, 1.0 + rr(), 1.0 + rr() * 1.2, 0.08, (0, 0, (rr() - 0.5) * 0.3)))
        put("steel", 0.02, bx(x - pw / 2 - 0.09, 0, -0.26, x - pw / 2 + 0.09, hh + 0.2, -0.08))
        kbox(x - pw / 2 - 0.09, 0, -0.26, x - pw / 2 + 0.09, hh + 0.2, -0.08)
        put("steel", 0.02, cyl(x - pw / 2, hh + 0.5, -0.17, 0.12, 0.6, 4, rt=0.0))
    put("steel", 0.02, bx(x1 - 0.09, 0, -0.26, x1 + 0.09, h + 0.2, -0.08))
    kbox(x1 - 0.09, 0, -0.26, x1 + 0.09, h + 0.2, -0.08)
    put("steel", 0.02, cyl(x1, h + 0.5, -0.17, 0.12, 0.6, 4, rt=0.0))


def leanto_a(w=5.0, d=3.6, seed=1):
    """a camp lean-to: a sheet of hull plate on a girder A-frame, its back to -z, a second sheet as a windbreak, a lamp"""
    rr = random.Random(seed).random
    put(("hull2", "bare", "olive", "hull")[int(rr() * 4)], 0.05, xf(extrude([(-d / 2, 0.0), (-d / 2 + 0.16, 0.0), (d / 2 + 0.12, 2.6), (d / 2 - 0.04, 2.6)], w, "x")[:2], (0, 0, 0)))
    for sx in (-w / 2 + 0.3, w / 2 - 0.3):
        put("steel", 0.02, strut((sx, 0, d / 2 - 0.1), (sx, 2.55, d / 2 - 0.1), 0.07, 4))
    put("bare", 0.04, xf(extrude([(-d / 2 + 0.3, 0.0), (d / 2 - 0.1, 0.0), (d / 2 - 0.1, 2.3)], 0.08, "x")[:2], (-w / 2 + 0.12, 0, 0)))
    put("dark", 0.03, bx(-w / 2 + 0.6, 0, -0.8, w / 2 - 0.6, 0.4, 0.4))          # bedrolls on a pallet of plate
    put("dark", 0.0, strut((0, 2.17, d / 2 - 0.25), (0, 2.36, d / 2 - 0.25), 0.015, 3))
    put("wlit", 0.0, ball(0, 2.05, d / 2 - 0.25, 0.12, 6, 4))


def pod_a():
    """a crashed lander's cabin, lived in: a squat capsule tipped on the ground, its hatch at +z, a porthole each side, a
    broken leg"""
    yc = 2.0
    put("hullpale", 0.08, ball(0, yc, 0, 2.6, 14, 9, (1.0, 0.85, 1.0)))
    put("dark", 0.05, cyl(0, 0.4, 0, 2.2, 0.8, 14, rt=2.5))
    for a in (0.6, 2.6, 4.4):
        put("steel", 0.03, strut((math.cos(a) * 2.3, 0.6, math.sin(a) * 2.3), (math.cos(a) * 3.4, 0.0, math.sin(a) * 3.4), 0.09, 4))
        put("steel", 0.03, cyl(math.cos(a) * 3.45, 0.05, math.sin(a) * 3.45, 0.4, 0.1, 8))
    put("bare", 0.05, bx(-0.9, 0, 1.6, 0.9, 2.4, 2.9))                          # the porch the hatch was moved to
    hatch(0, 0.12, 2.9)
    for sx in (-1, 1):
        with at(sx * 2.56, 0, sx * PI / 2):
            porthole(0, 2.2, 0.0, 0.3)
    put("steel", 0.02, strut((0.4, 4.1, 0), (0.4, 5.5, 0), 0.04, 4))
    put("redlamp", 0.0, ball(0.4, 5.55, 0, 0.08, 6, 4))


# =====================================================================================================================
# DRAFT B, "Stackyard": built from containers

def shack_b(var=0, seed=1, mark=True):
    """A container shack: a 20 ft box long along x, a door and a window cut in its +z face, a plate awning on two posts, a
    lamp; var 1 a second box across its roof, overhanging, with a ladder; var 2 a plate hut on its roof behind a rail."""
    rr = random.Random(seed).random
    c0 = OX[int(rr() * len(OX))]
    cbody(c0)
    cdoor(-1.3, 0, CW / 2)
    cwin(1.3, 1.45, CW / 2)
    put("bare", 0.04, xf(extrude([(CW / 2 - 0.05, 2.35), (CW / 2 + 1.8, 2.15), (CW / 2 + 1.8, 2.25), (CW / 2 - 0.05, 2.45)], 3.6, "x")[:2], (-0.6, 0, 0)))
    kslope(-2.4, 1.2, CW / 2 - 0.05, 2.45, CW / 2 + 1.8, 2.25, 0.12)
    for sx in (-2.3, 1.1):
        put("steel", 0.02, bx(sx - 0.05, 0, CW / 2 + 1.6, sx + 0.05, 2.16, CW / 2 + 1.7))
        kbox(sx - 0.05, 0, CW / 2 + 1.6, sx + 0.05, 2.16, CW / 2 + 1.7)
    if mark:
        with at(CL / 2, 0, PI / 2):
            jaw(0, 1.4, 0.02, 1.8, 0.8, 4)
    if var == 1:
        c1 = OX[(OX.index(c0) + 3) % len(OX)]
        with at(0.6, 0.5, PI / 2, CH):
            cbody(c1)
            cwin(1.4, 1.3, CW / 2)
        ladder_up(-CL / 2 - 0.3, 0.6, 0, CH + 1.0, PI / 2)
    elif var == 2:
        with at(0.8, 0, 0, CH):
            put("hull2", 0.05, bx(-1.6, 0, -1.0, 1.6, 2.2, 1.0))
            put("roof", 0.04, bx(-1.85, 2.2, -1.2, 1.85, 2.36, 1.2))
            kbox(-1.6, 0, -1.0, 1.6, 2.2, 1.0)
            kbox(-1.85, 2.2, -1.2, 1.85, 2.36, 1.2)
            cwin(0.5, 1.2, 1.0, 1.0, 0.6)
            put("dark", 0.0, bx(-1.3, 0, 1.0, -0.5, 1.9, 1.006))
        rail("steel", [(-CL / 2 + 0.15, CH, CW / 2 - 0.15), (-CL / 2 + 0.15, CH, -CW / 2 + 0.15), (-1.0, CH, -CW / 2 + 0.15)], every=1.3)
        ladder_up(-CL / 2 - 0.3, -0.4, 0, CH, PI / 2)
    ya = CH + 3.0 + (CH if var == 1 else 0)
    put("dark", 0.0, strut((-CL / 2 + 0.5, CH, -0.6), (-CL / 2 + 0.5, ya, -0.6), 0.03, 4))
    put("redlamp", 0.0, ball(-CL / 2 + 0.5, ya + 0.05, -0.6, 0.07, 6, 4))
    barrel(CL / 2 + 0.7, CW / 2 + 0.6, "rust")


def hall_b(liv="rustmoon"):
    """The den's hall, Stackyard: a back row of four boxes three high (z 0, front at +z), a wing of two boxes two high each
    side running forward, a railed catwalk of grating along the U at the first floor with two stairs down, doors and lit
    windows cut in every box's yard face, the chief's plate hut on the roof under the clan's sign (a lit jaw on a girder
    frame), a beacon mast, lamps."""
    k = 0
    xs = [(i - 1.5) * CL for i in range(4)]
    for lv in range(3):
        for i, x in enumerate(xs):
            with at(x, 0, 0, lv * CH):
                cbody(OX[(i * 2 + lv * 3) % len(OX)])
                if lv < 2:
                    cdoor(-1.4, 0, CW / 2) if (i + lv) % 2 == 0 else cwin(-1.4, 1.4, CW / 2)
                    cwin(1.4, 1.4, CW / 2)
                else:
                    cwin(-1.4, 1.5, CW / 2, 1.4, 0.7)
                    cwin(1.4, 1.5, CW / 2, 1.4, 0.7)
    WX = 2 * CL + CW / 2
    for sd in (-1, 1):
        for lv in range(2):
            for j in range(2):
                with at(sd * WX, -CW / 2 + CL / 2 + j * CL, PI / 2 * sd, lv * CH):
                    cbody(OX[(j * 3 + lv + (2 if sd > 0 else 0)) % len(OX)])
                with at(sd * (WX - CW / 2), (3.3, 7.9)[j], -sd * PI / 2, lv * CH):    # (the yard face)
                    if (j + lv) % 2 == 0:
                        cdoor(0, 0, 0)
                    else:
                        cwin(0, 1.4, 0)
    # the catwalk: grating at the first floor along the U, on brackets, a rail; stairs down at the wings' ends
    y1 = CH
    cz0, cz1 = CW / 2, CW / 2 + 1.3
    xi = WX - CW / 2
    put("dark", 0.03, bx(-xi, y1 - 0.1, cz0, xi, y1, cz1))
    kbox(-xi, y1 - 0.1, cz0, xi, y1, cz1)
    for sd in (-1, 1):
        put("dark", 0.03, bx(sd * xi, y1 - 0.1, cz0, sd * (xi - 1.3), y1, CL * 2 - CW / 2 - 0.2))
        kbox(sd * xi, y1 - 0.1, cz1, sd * (xi - 1.3), y1, CL * 2 - CW / 2 - 0.2)
    for x in [-xi + 0.6 + i * (2 * xi - 1.2) / 8 for i in range(9)]:            # brackets to the boxes' faces
        put("steel", 0.0, strut((x, y1 - 0.1, cz1 - 0.1), (x, y1 - 1.0, cz0 + 0.02), 0.05, 4))
    for sd in (-1, 1):
        for z in (4.0, 7.0, 10.0):
            put("steel", 0.0, strut((sd * (xi - 1.2), y1 - 0.1, z), (sd * (xi - 0.02), y1 - 1.0, z), 0.05, 4))
    rail("steel", [(-xi + 1.3, y1, cz1), (xi - 1.3, y1, cz1)], every=2.0)
    for sd in (-1, 1):
        rail("steel", [(sd * (xi - 1.3), y1, cz1), (sd * (xi - 1.3), y1, CL * 2 - CW / 2 - 0.2)], every=2.0)
        with at(sd * (xi - 0.65), 0, 0):
            stair(-0.6, 0.6, CL * 2 - CW / 2 + 3.6, 0.0, CL * 2 - CW / 2 - 0.2, y1)
    # the chief's hut on the roof and the clan's sign over it
    yr = 3 * CH
    with at(0, -0.1, 0, yr):
        put("hull2", 0.06, bx(-3.6, 0, -1.0, 3.6, 2.6, 1.1))
        put("roof", 0.05, bx(-4.0, 2.6, -1.3, 4.0, 2.8, 1.5))
        kbox(-3.6, 0, -1.0, 3.6, 2.6, 1.1)
        kbox(-4.0, 2.6, -1.3, 4.0, 2.8, 1.5)
        kbox(-4.4, 4.0, -0.15, 4.4, 7.0, 0.05)
        cwin(-1.6, 1.4, 1.1, 1.6, 0.8)
        cwin(1.6, 1.4, 1.1, 1.6, 0.8)
        put("dark", 0.0, bx(-0.45, 0, 1.1, 0.45, 2.1, 1.106))
        for sx in (-4.2, 4.2):
            put("steel", 0.03, bx(sx - 0.1, 0, -0.2, sx + 0.1, 7.2, 0.0))
        put("dark", 0.05, bx(-4.4, 4.0, -0.15, 4.4, 7.0, 0.05))
        jaw(0, 5.5, 0.05, 7.6, 2.4, 6, "rustmoon_lit")
        put("dark", 0.02, cyl(-3.0, 2.8 + 3.0, -0.9, 0.08, 6.0, 6, rt=0.05))
        put("redlamp", 0.0, ball(-3.0, 8.9, -0.9, 0.2, 8, 6))
    rail("steel", [(-xi + CW, yr, CW / 2 - 0.15), (xi - CW, yr, CW / 2 - 0.15)], every=2.0)
    for x in (-9.0, 9.0):
        post_lamp(x, 7.5)


def lookout_b():
    """The lookout, Stackyard: three boxes stood on end, each turned a quarter from the one below (18 m), a railed grating
    deck on top with the searchlight and a beacon mast, a caged ladder up the +x face, guys to three anchors."""
    h = 0.0
    for i in range(3):
        with at(0, 0, i * PI / 2, h):
            put(OX[(i * 2 + 1) % len(OX)], 0.06, bx(-CW / 2, 0, -CH / 2, CW / 2, CL, CH / 2))
            kbox(-CW / 2, 0, -CH / 2, CW / 2, CL, CH / 2)
            for sx in (-1, 1):
                for sz in (-1, 1):
                    put("dark", 0.02, bx(sx * (CW / 2 - 0.14), 0, sz * (CH / 2 - 0.14), sx * (CW / 2 + 0.02), CL, sz * (CH / 2 + 0.02)))
            if i == 2:
                cwin(0, CL * 0.6, CH / 2, 1.0, 0.7)
        h += CL
    put("dark", 0.05, bx(-2.4, h, -2.4, 2.4, h + 0.2, 2.4))
    kbox(-2.4, h, -2.4, 2.4, h + 0.2, 2.4)
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        put("steel", 0.0, strut((sx * 1.2, h - 1.6, sz * 1.2), (sx * 2.3, h, sz * 2.3), 0.06, 4))
    rail("steel", [(2.3, h + 0.2, 0.7), (2.3, h + 0.2, 2.3), (-2.3, h + 0.2, 2.3), (-2.3, h + 0.2, -2.3), (2.3, h + 0.2, -2.3), (2.3, h + 0.2, -0.7)], every=1.6)
    ladder_up(CW / 2 + 0.35, 0, 0, h, PI / 2)
    for i in range(int(h / 0.9)):
        y = 2.4 + i * 0.9
        if y > h:
            break
        put("steel", 0.0, xf(sector([(0.4, -0.02), (0.44, -0.02), (0.44, 0.02), (0.4, 0.02)], -PI / 2, PI / 2, 6), (CW / 2 + 0.35, y, 0), (0, 0, 0)))
        for sz in (-0.42, 0.42):
            put("steel", 0.0, strut((CW / 2 + 0.37, y, sz), (CW / 2 - 0.02, y, sz), 0.02, 3))
    for y in (1.5, 5.0, 8.5, 12.0, 15.5):
        for sz in (-0.23, 0.23):
            put("steel", 0.0, strut((CW / 2 + 0.35, y, sz), (CW / 2 - 0.02, y, sz), 0.025, 3))
    for a in (0.5, 2.6, 4.7):
        put("dark", 0.0, strut((math.cos(a) * 1.0, h - 0.3, math.sin(a) * 1.0), (math.cos(a) * 11, 0.2, math.sin(a) * 11), 0.025, 3))
        put("dark", 0.03, bx(math.cos(a) * 11 - 0.35, 0, math.sin(a) * 11 - 0.35, math.cos(a) * 11 + 0.35, 0.3, math.sin(a) * 11 + 0.35))
    put("dark", 0.02, cyl(-1.6, h + 2.2, -1.6, 0.07, 4.0, 6, rt=0.05))
    put("redlamp", 0.0, ball(-1.6, h + 4.3, -1.6, 0.18, 8, 6))
    put("dark", 0.03, bx(-0.3, h + 0.2, 1.0, 0.3, h + 0.6, 1.6))
    with at(0, -0.3, 0, h + 0.2):
        searchlight()
    with at(0, CH / 2, 0, 0):
        jaw(0, CL * 0.45, 0.01, 1.9, 1.0, 4)
    return h + 0.2


def boxwall_b(n, seed=1, rows=2):
    """a wall of 20 ft boxes end to end along x (outside +z), rows high, centred on x 0"""
    rr = random.Random(seed).random
    for lv in range(rows):
        for i in range(n):
            with at((i - (n - 1) / 2) * CL, 0, 0, lv * CH):
                cbody(OX[int(rr() * len(OX))], posts=lv == rows - 1 or i % 2 == 0)


def gatehouse_b(gap=8.0):
    """a gate: two boxes stood either side of the opening (along z) carrying a 40 ft box across it, a lit window toward
    +z, the clan's jaw over the opening, lamps"""
    for sd in (-1, 1):
        for lv in range(2):
            with at(sd * (gap / 2 + CW / 2), 0, PI / 2, lv * CH):
                cbody(OX[(lv + (2 if sd > 0 else 0)) % len(OX)])
    with at(0, 0, 0, 2 * CH):
        cbody("ox_grey", CL40)
        cwin(-3.0, 1.4, CW / 2)
        cwin(3.0, 1.4, CW / 2)
    with at(0, CW / 2, 0, 0):
        put("dark", 0.03, bx(-1.6, 2 * CH - 1.4, 0.0, 1.6, 2 * CH - 0.1, 0.06))
        jaw(0, 2 * CH - 0.75, 0.06, 2.8, 1.0, 5, "rustmoon_lit")
        for sx in (-1.2, 1.2):
            put("steel", 0.0, strut((sx, 2 * CH - 0.1, 0.03), (sx, 2 * CH, 0.03), 0.03, 4))
    for sd in (-1, 1):
        post_lamp(sd * (gap / 2 + CW + 0.6), CW / 2 + 0.6, 4.2)


def tent_b(L=6.0, r=1.8, slot="fabric"):
    """an inflatable shelter: a half tube of fabric on the ground, ribbed, its lock at +z (a stubby box with a door), a
    lamp"""
    put(slot, 0.05, xf(sector([(r - 0.12, -L / 2), (r, -L / 2), (r, L / 2), (r - 0.12, L / 2)], 0, PI, 12), (0, 0, 0), (-PI / 2, 0, 0)))
    put(slot, 0.05, xf(sector([(0.01, -0.06), (r - 0.06, -0.06), (r - 0.06, 0.06), (0.01, 0.06)], 0, PI, 12), (0, 0, -L / 2 + 0.06), (-PI / 2, 0, 0)))
    for z in (-L / 2 + 1.2, 0.0, L / 2 - 1.2):
        put("khaki", 0.0, xf(sector([(r, -0.12), (r + 0.06, -0.12), (r + 0.06, 0.12), (r, 0.12)], 0, PI, 12), (0, 0, z), (-PI / 2, 0, 0)))
    put("bare", 0.04, bx(-0.9, 0, L / 2 - 0.3, 0.9, 2.0, L / 2 + 1.2))
    khcyl(0, 0, 0, r, L)
    kbox(-0.9, 0, L / 2 - 0.3, 0.9, 2.0, L / 2 + 1.2)
    put("dark", 0.0, bx(-0.5, 0.05, L / 2 + 1.2, 0.5, 1.85, L / 2 + 1.206))
    put("wlit", 0.0, ball(0.68, 1.9, L / 2 + 1.3, 0.1, 6, 4))
