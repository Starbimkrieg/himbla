# PROPOSAL: a pirate den stood up from one draft of the pirate kit (tools/blender/pirate_kit.py, docs/pirate-proposals), on
# the spots the game keeps (world.js buildGulch, buildCamp; enemies.js setupCore): a den's flag at (20, 20) and its signal
# pylon at (24, 24), the heat lamps on a ring at 60 m; a camp's flag at the middle, its fire at (0, 8), its pylon at (0, 18),
# its three lamps on a ring at 14 m.
#
#   PIR_DRAFT=a|b PIR_SET=den|hold|camp|pieces
#   MOONRUNNER_REPO=<repo> blender -b --factory-startup --python tools/blender/proposals/pirate_den.py
#   (preview_pirate.py builds each and renders the review pictures)
#
# den: Scrapjaw Gulch, Blackrock Den and Gloom Harbor (one plan; the game would turn or mirror it per den). hold: Rustmoon
# Hold, its ring of wrecks (A) or of containers (B) at 78 m with gates. camp: a pirate camp. pieces: the draft's pieces lined
# up. Each set prints its layout check (CHECK lines, then a summary): every footprint at least 2 m from every other, the kept
# spots clear, the light strings' poles and wires clear of what they pass. A concept for review: nothing here is exported.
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
rad = math.radians

# ---- footprints (local rects x0, z0, x1, z1) for the check ----
SHACKS_A = [(6.0, 5.0, 3.6), (8.0, 5.5, 4.2), (5.0, 4.4, 3.2), (9.0, 6.0, 4.6)]
FOOT = {
    "hall": (-23.0, -7.3, 25.6, 14.3) if A else (-14.7, -1.4, 14.7, 15.2),
    "lookout": (-3.3, -3.3, 3.3, 3.3) if A else (-2.5, -2.5, 2.5, 2.5),
    "fire": (-2.5, -2.5, 2.5, 2.5),
    "stash": (-1.9, -4.1, 1.9, 4.1),
    "pod": (-3.6, -3.6, 3.6, 3.6),
    "tent": (-1.9, -3.0, 1.9, 4.3),
}
FP, POLES, WIRES = [], [], []          # (name, corners, kind); pole points; wire segments


def wpt(x, z):
    v = _M[-1] @ Vector((x, 0, z))
    return (v.x, v.z)


def foot(name, rect, kind="bld"):
    x0, z0, x1, z1 = rect
    FP.append((name, [wpt(x0, z0), wpt(x1, z0), wpt(x1, z1), wpt(x0, z1)], kind))


def grow(rect):
    """a footprint grown to take in the berm the last wreck was banked with (A)"""
    if not A or BERM[0] is None:
        return rect
    b = BERM[0]
    return (min(rect[0], b[0]), min(rect[1], b[1]), max(rect[2], b[2]), max(rect[3], b[3]))


def keep(name, x, z, r):
    """a spot the game builds on (flag, pylon, lamp, fire): kept clear"""
    FP.append((name, [(x - r, z - r), (x + r, z - r), (x + r, z + r), (x - r, z + r)], "keep"))


def facing(x, z):
    """the yaw that turns a piece's front (+z) toward the middle"""
    return math.atan2(-x, -z)


def placed(x, z, yaw=None):
    return at(x, z, facing(x, z) if yaw is None else yaw)


def shack(i, x, z, yaw=None):
    with placed(x, z, yaw):
        if A:
            w, d, h = SHACKS_A[i % len(SHACKS_A)]
            shack_a(w, d, h, ("hull2", "hull", "olive", "plum", "hullpale")[i % 5], seed=i + 1, awning=i % 3 != 2)
            foot(f"shack{i}", (-w / 2 - 0.5, -d / 2 - 0.5, w / 2 + 2.1, d / 2 + 2.3))
        else:
            var = (0, 1, 2, 0, 2, 1)[i % 6]
            shack_b(var, seed=i + 1)
            foot(f"shack{i}", (-CL / 2 - 0.8, -2.6 if var == 1 else -CW / 2 - 0.2, CL / 2 + 1.2, 3.6 if var == 1 else CW / 2 + 1.8))


def lookout(x, z):
    with at(x, z, facing(x, z)):
        if A:
            lookout_a(15.0)
        else:
            lookout_b()
            for a in (0.5, 2.6, 4.7):
                foot("guy anchor", (math.cos(a) * 11 - 0.6, math.sin(a) * 11 - 0.6, math.cos(a) * 11 + 0.6, math.sin(a) * 11 + 0.6))
        foot("lookout", FOOT["lookout"])


def stash(x, z, yaw, n=2):
    with at(x, z, yaw):
        for sx in (-2.2, 2.2):
            with at(sx, 0):
                containers(n)
        foot("stash", (-4.1, -4.1, 4.1, 4.1))


def junk(x, z, R, H, seed):
    with at(x, z):
        heap(R, H, int(R * 4), seed)
        foot("heap", (-R, -R, R, R))


def clear_of(x, z, r, m=1.0):
    """nothing within m of a square r round (x, z), no pole in it, no wire across it"""
    sq = [(x - r - m, z - r - m), (x + r + m, z - r - m), (x + r + m, z + r + m), (x - r - m, z + r + m)]
    for n, poly, k in FP:
        if max(q[0] for q in poly) > sq[0][0] and min(q[0] for q in poly) < sq[1][0] and max(q[1] for q in poly) > sq[0][1] and min(q[1] for q in poly) < sq[2][1]:
            return False
    for a, b in WIRES:
        for t in range(21):
            q = (a[0] + (b[0] - a[0]) * t / 20, a[1] + (b[1] - a[1]) * t / 20)
            if abs(q[0] - x) < r + m and abs(q[1] - z) < r + m:
                return False
    return True


def junk_near(x, z, seed, r=3.0):
    """a pile of junk at the first clear spot spiralling out from (x, z); none if there's no room within 10 m"""
    for i in range(60):
        a, d = i * 2.4, math.sqrt(i) * 1.3
        px, pz = x + math.cos(a) * d, z + math.sin(a) * d
        if clear_of(px, pz, r):
            with at(px, pz):
                clutter(seed)
                foot("junk", (-r, -r, r, r), "junk")
            return


def string(pts, h=5.0):
    light_string(pts, h)
    for i, p in enumerate(pts):
        POLES.append(p)
        if i:
            WIRES.append((pts[i - 1], p))


def arc(r, a0, a1, n):
    return [(math.cos(rad(a0 + (a1 - a0) * i / (n - 1))) * r, math.sin(rad(a0 + (a1 - a0) * i / (n - 1))) * r) for i in range(n)]


def den_keeps(hold=False):
    keep("flag", 20, 20, 1.5)
    keep("pylon", 24, 24, 3.5)
    for i in range(6):
        a = i / 6 * TAU + 0.3
        keep(f"lamp{i}", math.cos(a) * 60, math.sin(a) * 60, 1.5)


def den(hold=False):
    """a den (or the Hold's inside): the hall at the back of the yard facing it, the fire and the stolen cargo in the yard,
    the lookout, shacks round the yard facing in, heaps, a light string round the yard"""
    den_keeps(hold)
    hz = -36 if hold else -42
    with at(0, hz, 0):
        hall_a() if A else hall_b()
        foot("hall", grow(FOOT["hall"]))
    with at(-6, 4):
        campfire()
        foot("fire", FOOT["fire"], "keep")
    for x, z in ((-3, 6.5), (-9.5, 2.5)):
        burn_barrel(x, z)
    stash(44, -8, 0.4) if hold else stash(36, -16, 0.4)
    lookout(-30, 30)
    if hold:
        spots = [(20, 50), (165, 52), (190, 60), (145, 57), (60, 56), (35, 56), (210, 50), (330, 58), (100, 40), (125, 32)]
        heaps = [((-20, 50), 6, 4), ((62, -4), 5, 3.4)]
    else:
        spots = [(5, 62), (30, 52), (52, 70), (100, 58), (122, 72), (158, 56), (180, 72), (212, 56), (236, 70), (310, 70),
                 (326, 52), (350, 74), (75, 82), (190, 88)]
        heaps = [((-74, -34), 6, 4), ((70, -42), 6, 4), ((-22, 88), 5, 3.4)]
    for i, (a, r) in enumerate(spots):
        shack(i, math.cos(rad(a)) * r, math.sin(rad(a)) * r)
    for i, ((x, z), R, H) in enumerate(heaps):
        junk(x, z, R, H, 11 + i)
    string(arc(30, -50, 225, 9) if not hold else arc(26, -40, 220, 8))
    for i in range(len(spots)):                                  # junk between neighbouring shacks, where there's room
        (a0, r0), (a1, r1) = sorted(spots)[i], sorted(spots)[(i + 1) % len(spots)]
        a = (a0 + ((a1 - a0) % 360) / 2) % 360
        junk_near(math.cos(rad(a)) * (min(r0, r1) - 4), math.sin(rad(a)) * (min(r0, r1) - 4), 100 + i)
    for i in range(6):                                           # (the game's heat lamps, for the picture)
        a = i / 6 * TAU + 0.3
        post_lamp(math.cos(a) * 60, math.sin(a) * 60, 5.0)


def hold_wall():
    """Rustmoon Hold's ring at 78 m: A five wrecks laid round it with plate stockade between, two gaps left as gates with
    lamps; B a wall of boxes two high on 27 sides of three, three of them gatehouses, plate panels filling either side"""
    R = 78.0
    if A:
        gates = (1, 3)
        for i in range(5):
            a = i / 5 * TAU + 0.4
            L = 34 + (i % 2) * 8
            with at(math.cos(a) * R, math.sin(a) * R, -a + PI / 2 + (PI if i % 2 else 0)):
                wreck(L, 7.0, 0.62, opened=False, bridge=i % 2 == 0, seed=20 + i, berm=3.8, bow=False)
                foot(f"wreck{i}", grow((-L / 2 - 2.6, -7.2, L / 2 + 5.4, 7.2)))
        for i in range(5):                                       # between wreck i and i + 1
            a0 = i / 5 * TAU + 0.4 + (21 + (i % 2) * 4 + 3) / R
            a1 = (i + 1) / 5 * TAU + 0.4 - (21 + ((i + 1) % 2) * 4 + 3) / R
            if i in gates:
                for a in (a0 + 2.5 / R, a1 - 2.5 / R):
                    post_lamp(math.cos(a) * (R - 3), math.sin(a) * (R - 3), 4.5)
                continue
            n = max(1, round((a1 - a0) * R / 10))
            for j in range(n):
                b0, b1 = a0 + (a1 - a0) * j / n, a0 + (a1 - a0) * (j + 1) / n
                p0 = (math.cos(b0) * R, math.sin(b0) * R)
                p1 = (math.cos(b1) * R, math.sin(b1) * R)
                mx, mz = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
                ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
                with at(mx, mz, math.atan2(mx, mz)):            # (its outside +z: away from the middle)
                    stockade_a(-ln / 2, ln / 2, seed=40 + i * 7 + j)
    else:
        N, per = 27, 3
        side = per * CL
        Rp = side / (2 * math.sin(PI / N))
        gates = (2, 11, 20)
        for i in range(N):
            a = (i + 0.5) / N * TAU
            apo = Rp * math.cos(PI / N)
            with at(math.cos(a) * apo, math.sin(a) * apo, math.atan2(math.cos(a), math.sin(a))):
                if i in gates:
                    gatehouse_b(8.0)
                    for sd in (-1, 1):
                        x0 = sd * (4.0 + CW)
                        x1 = sd * side / 2
                        put("rust", 0.04, bx(min(x0, x1), 0, -0.1, max(x0, x1), 3.4, 0.1))
                        put("steel", 0.02, bx(x1 - 0.1, 0, -0.3, x1 + 0.1, 3.6, -0.1))
                else:
                    boxwall_b(per, seed=60 + i)


def camp():
    """a pirate camp: five shelters round the fire at 28 m facing it, the stolen cargo, a light string"""
    keep("flag", 0, 0, 1.5)
    keep("pylon", 0, 18, 3.5)
    for i in range(3):
        a = i / 3 * TAU
        keep(f"lamp{i}", math.cos(a) * 14, math.sin(a) * 14, 1.5)
    with at(0, 8):
        campfire()
    for i in range(5):
        a = i / 5 * TAU + 0.35
        x, z = math.cos(a) * 28, math.sin(a) * 28
        with placed(x, z):
            if A:
                if i == 0:
                    pod_a()
                    foot("pod", FOOT["pod"])
                elif i == 3:
                    shack_a(6.0, 5.0, 3.4, "olive", seed=7)
                    foot("shack", (-3.5, -3.0, 5.1, 4.8))
                else:
                    leanto_a(5.0, 3.6, seed=i)
                    foot("lean-to", (-2.9, -1.8, 2.5, 2.0))
            else:
                if i in (0, 3):
                    shack_b(0 if i == 0 else 2, seed=i + 3)
                    foot("shack", (-CL / 2 - 0.8, -CW / 2 - 0.2, CL / 2 + 1.2, CW / 2 + 1.8))
                else:
                    tent_b(6.0, 1.8, ("fabric", "khaki", "olive")[i % 3])
                    foot("tent", FOOT["tent"])
    stash(-24, -6, 0.8, 1)
    string([(-14, -8), (0, -16), (14, -8)], 4.0)
    keep("fire", 0, 8, 2.5)
    for i in range(5):
        a = i / 5 * TAU + 0.35
        junk_near(math.cos(a + 0.6) * 24, math.sin(a + 0.6) * 24, 200 + i)
    for i in range(3):
        a = i / 3 * TAU
        post_lamp(math.cos(a) * 14, math.sin(a) * 14, 4.0)


def pieces():
    """the draft's pieces in a row: the hall, shacks, the lookout, a stretch of the Hold's ring with a gate, a heap, the camp
    pieces, a light string"""
    with at(0, 0):
        hall_a() if A else hall_b()
    figure(4, 9)
    if A:
        for i, (w, d, h) in enumerate(SHACKS_A[:3]):
            with at(-14 + i * 12, 34):
                shack_a(w, d, h, ("hull2", "olive", "plum")[i], seed=i + 1, awning=i != 2)
    else:
        for i in range(3):
            with at(-14 + i * 12, 34):
                shack_b(i, seed=i + 2)
    figure(-10, 40)
    with at(32, 34):
        lookout_a(15.0) if A else lookout_b()
    figure(35, 39)
    with at(0, 64):
        if A:
            with at(-14, 0, PI / 2):
                wreck(34, 7.0, 0.62, opened=False, bridge=True, seed=21, berm=3.8, bow=False)
            stockade_a(6, 26, seed=5)
        else:
            boxwall_b(3, seed=3)
            with at(-18.2 - 6.45 + 0.0, 0):
                gatehouse_b(8.0)
    with at(46, 64):
        heap(6, 4, 24, 11)
    with at(-40, 30):
        if A:
            pod_a()
            with at(0, 9):
                leanto_a(5.0, 3.6, seed=2)
        else:
            tent_b(6.0, 1.8)
            with at(-5, 0):
                tent_b(6.0, 1.8, "khaki")
    with at(-40, 48):
        campfire()
    string([(-30, 50), (-20, 52), (-10, 50)], 4.0)


def check(label):
    """footprints 2 m apart (kept spots 1 m), poles and wires clear"""
    def sep(P, Q, m):
        for poly in (P, Q):
            for i in range(len(poly)):
                ax, az = poly[i]
                bx_, bz = poly[(i + 1) % len(poly)]
                nx, nz = bz - az, -(bx_ - ax)
                ln = math.hypot(nx, nz)
                nx, nz = nx / ln, nz / ln
                pa = [px * nx + pz * nz for px, pz in P]
                qa = [px * nx + pz * nz for px, pz in Q]
                if min(pa) - max(qa) >= m or min(qa) - max(pa) >= m:
                    return True
        return False

    def inside(p, poly, m=0.0):
        cx = sum(q[0] for q in poly) / len(poly)
        cz = sum(q[1] for q in poly) / len(poly)
        for i in range(len(poly)):
            ax, az = poly[i]
            bx_, bz = poly[(i + 1) % len(poly)]
            nx, nz = bz - az, -(bx_ - ax)
            ln = math.hypot(nx, nz)
            nx, nz = nx / ln, nz / ln
            if (cx - ax) * nx + (cz - az) * nz > 0:
                nx, nz = -nx, -nz
            if (p[0] - ax) * nx + (p[1] - az) * nz > m:
                return False
        return True

    bad = []
    for i in range(len(FP)):
        for j in range(i + 1, len(FP)):
            n1, p1, k1 = FP[i]
            n2, p2, k2 = FP[j]
            if k1 == "keep" and k2 == "keep":
                continue
            if k1 == "junk" and k2 == "junk":
                continue
            m = 1.0 if ("keep" in (k1, k2) or "junk" in (k1, k2)) else 2.0
            if not sep(p1, p2, m):
                bad.append(f"{n1} and {n2} closer than {m} m")
    for p in POLES:
        for n, poly, k in FP:
            if inside(p, poly, 0.5):
                bad.append(f"a light-string pole at ({p[0]:.1f}, {p[1]:.1f}) in {n}")
    for a, b in WIRES:
        for n, poly, k in FP:
            if k == "keep":
                continue
            for t in range(1, 20):
                q = (a[0] + (b[0] - a[0]) * t / 20, a[1] + (b[1] - a[1]) * t / 20)
                if inside(q, poly):
                    bad.append(f"a light-string wire through {n}")
                    break
    for b_ in bad:
        print("CHECK", b_)
    print(f"CHECKED {D} {label}: {len([f for f in FP if f[2] != 'keep'])} footprints, {len(POLES)} poles: {len(bad)} problems")


if SET == "pieces":
    pieces()
elif SET == "camp":
    camp()
    check("camp")
elif SET == "hold":
    den(hold=True)
    hold_wall()
    check("hold")
else:
    den()
    check("den")

OBJS = flush_all(ROOT, "pd_")
print("pirate:", D, SET, tri_count(OBJS), "triangles")
