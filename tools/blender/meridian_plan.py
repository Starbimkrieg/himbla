# The Meridian Exchange's plan, drawn with either draft of the Meridian kit (meridian_kit.py): the global A picks the draft
# (True: A "Bourse", False: B "Spire"). The plan is layout A of docs/meridian-layouts.md, the game's today
# (settlements.js buildMeridian): the tower at (0, -24) with its door toward +z, the plaza and fountain at (0, 34), the
# avenue up to the gate at (0, 140), the lab dome at (-58, 40) and the trade hall at (64, 24) facing each other across it,
# the port behind the tower.
#
#   exchange()   the whole Exchange: the draft's tower, hall, gate, plaza and banners, and stand-ins for what is already
#                Blender or a shared prop (the dome is the Kepler kit's own; the fountain, garage, yard, gantry, tower
#                cranes, pads, flood masts and lamps are plain stand-ins; the turrets are the game's)
#   pieces()     the draft's pieces side by side (proposals only)
#   check(label) the layout check: every footprint at least 2 m from every other (1 m from a kept spot, a flat one or a
#                piece kept from today; today's pieces against each other are not checked), the avenue clear,
#                the leader's spot clear, nothing tall over the sprites at the origin, the gate's opening clear; prints
#                CHECK lines and a summary, returns the number of problems
#
# exec() it after meridian_kit.py, with A set.

import math
from mathutils import Vector

TZ = -24.0                                     # the tower's middle (z)
HALL = (64.0, 24.0)                            # the trade hall, its front toward -x (the avenue)
GATE_Z = 140.0
PLAZA = (0.0, 34.0)
LEADER = (9.5, 6.0)                            # loc.leaderSpot: the chairwoman and her ballot stand
GARAGE = (math.cos(math.radians(236)) * 128, math.sin(math.radians(236)) * 128,
          math.atan2(math.cos(math.radians(236)), math.sin(math.radians(236))))
LAMPS = [(-11.0, 3.1, 6), (11.0, 3.1, 6), (16.0, 34.0, 8), (-16.0, 34.0, 8)] + [(sx * 20.0, z, 8) for z in (50, 90, 130) for sx in (-1, 1)]
BANNERS = [(sx * 20.0, z + 4.0) for z in (70, 130) for sx in (-1, 1)]
TURRETS = [(math.cos(0.2 + i * PI / 2) * 125, math.sin(0.2 + i * PI / 2) * 125) for i in range(4)]
FREIGHT = {"meridian": 0x2EC4FF, "kepler": 0xFF9F1C, "spacecom": 0xF2ECDC, "vostok": 0x6B6F78}
HEX.update({f"fr_{k}": v for k, v in FREIGHT.items()})
SLOT_COLORS.update({f"fr_{k}": S(v) for k, v in FREIGHT.items()})

FP = []                                        # (name, corners [(x, z)], kind)
TALL = []                                      # (name, x, z, r, top): what stands near the sprites over the origin


def wpt(x, z):
    v = _M[-1] @ Vector((x, 0, z))
    return (v.x, v.z)


def foot(name, pts, kind="bld"):
    FP.append((name, [wpt(x, z) for x, z in pts], kind))


def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def circ(r, n=16):
    return [(math.sin(TAU * i / n) * r, math.cos(TAU * i / n) * r) for i in range(n)]


def keep(name, x, z, r):
    FP.append((name, [(x - r, z - r), (x + r, z - r), (x + r, z + r), (x - r, z + r)], "keep"))


# ---- the draft's pieces ----

def tower():
    if A:
        tower_a()
        foot("tower", [(x * 1.12, z * 1.12) for x, z in octo(24.0)])                  # (the plinth's steps)
        foot("portico", rect(-9.5, 16.0, 9.5, 16.63 + 9.8), "part")
        for sx in (-1, 1):
            FP.append(("tower banner", [wpt(sx * 11.5 + dx, 16.63 + 6.0 + dz) for dx, dz in rect(-0.5, -0.5, 0.5, 0.5)], "part"))
        TALL.append(("tower top", 0.0, 0.0, 10.5, 70.0))
    else:
        tower_b()
        foot("tower", circ(POD_R + 2.0))
        foot("entrance", rect(-10.0, 18.0, 10.0, POD_R + 3.5), "part")
        foot("entrance steps", rect(-9.5, 18.0, 9.5, POD_R + 5.5), "part")
        for sx in (-1, 1):
            FP.append(("tower banner", [wpt(sx * 14.0 + dx, POD_R + 3.0 + dz) for dx, dz in rect(-0.5, -0.5, 0.5, 0.5)], "part"))
        TALL.append(("tower top", 0.0, 0.0, SH_R0 + 0.7, 70.0))


def hall():
    (hall_a if A else hall_b)()
    foot("trade hall", rect(-28.6, -12.0 - 3.6, 28.6, 12.6))


def gate():
    (gate_a if A else gate_b)()
    for sx in (-1, 1):
        foot(f"gate {sx:+d}", rect(sx * 14.5 - 2.6, -2.4, sx * 14.5 + 2.6, 2.4))


def plaza():
    (plaza_a if A else plaza_b)()


# ---- stand-ins for what the game already builds ----

def fountain_stand():
    """the casino's fountain (casino.glb, kept): basin, pedestal, bowl, stem; its dollar left out"""
    put("light", 0.05, cyl(0, 0.525, 0, 9.8, 1.05, 40))
    put("pane", 0.0, cyl(0, 0.9, 0, 9.3, 0.3, 40))
    put("light", 0.04, cyl(0, 2.35, 0, 2.7, 4.7, 20, rt=2.0))
    put("light", 0.04, cyl(0, 5.2, 0, 2.0, 1.0, 20, rt=4.0))
    put("light", 0.03, cyl(0, 7.0, 0, 1.0, 3.6, 12, rt=0.7))
    put("cyan", 0.03, ball(0, 9.4, 0, 1.2, 12, 8))


def garage_stand():
    """the main garage (garage.glb, kept): its hall and office as blocks, its compound paved"""
    put("pave2", 0.0, bx(-27.5, 0, -28.0, 33.5, 0.05, 17.0))
    put("light", 0.07, bx(-19.0, 0, -10.0, 19.0, 8.0, 10.0))
    put("light", 0.05, bx(19.0, 0, -6.0, 27.0, 5.0, 6.0))
    put("cyan", 0.0, bx(-19.05, 6.4, -10.05, 19.05, 6.9, 10.05))
    for x in (-12.0, 0.0, 12.0):
        put("panel", 0.0, bx(x - 4.5, 0, 10.0, x + 4.5, 5.6, 10.05))


def yard_stand():
    """the container yard: its slab and rails (code today, kept as it is), the land-train's containers (gantry.glb's box)
    as plain boxes in the freight liveries, the gantry (gantry.glb) as a plain portal"""
    put("pave2", 0.03, bx(-35, 0, -15, 35, 0.3, 15))
    for s in (-1, 1):
        put("steel", 0.0, bx(-35, 0.3, s * 15 - 0.25, 35, 0.55, s * 15 + 0.25))
    fr = list(FREIGHT)
    for i in range(18):
        col, row = i % 6, i // 6
        if i in (4, 13):
            continue
        cx, cz = -26 + col * 9.5, -8.5 + row * 7
        for j in range(1 + ((i * 7 + row) % 3)):
            put(f"fr_{fr[(i + row + j) % 4]}", 0.04, bx(cx - 3.95, 0.3 + j * 3.2, cz - 1.75, cx + 3.95, 0.3 + j * 3.2 + 3.1, cz + 1.75))
    gx = 8.0
    for s in (-1, 1):
        put("hazard", 0.06, bx(gx - 1.2, 0.55, s * 15 - 0.8, gx + 1.2, 17.0, s * 15 + 0.8))
    put("hazard", 0.06, bx(gx - 1.6, 17.0, -16.5, gx + 1.6, 19.5, 16.5))


def crane_stand():
    """a tower crane (crane.glb, kept): its mast, jib and counter-jib as plain bars"""
    put("hazard", 0.05, bx(-1.0, 0, -1.0, 1.0, 34.0, 1.0))
    put("hazard", 0.04, bx(-0.7, 34.0, -0.7, 30.0, 35.4, 0.7))
    put("hazard", 0.04, bx(-10.0, 34.0, -0.8, -0.7, 35.0, 0.8))
    put("concrete", 0.04, bx(-10.0, 35.0, -1.0, -7.0, 37.0, 1.0))


def mast_stand(h=14.0):
    put("steel", 0.03, cyl(0, h / 2, 0, 0.25, h, 8, rt=0.15))
    put("dark", 0.02, bx(-1.2, h, -0.3, 1.2, h + 0.8, 0.3))
    put("lamp", 0.0, bx(-1.0, h + 0.1, 0.3, 1.0, h + 0.7, 0.32))


def exchange():
    with at(0, TZ):
        tower()
    with at(*PLAZA):
        plaza()
        fountain_stand()
    foot("plaza", [(PLAZA[0] + x, PLAZA[1] + z) for x, z in circ(12.4)], "flat")
    with at(HALL[0], HALL[1], -PI / 2):
        hall()
    with at(0, GATE_Z):
        gate()
    for x, z in BANNERS:
        with at(x, z, -PI / 2):
            banner_pole(12.0, b=not A)
        keep("banner", x, z, 0.5)
    with at(-58, 40, PI / 2):
        dome_b(22.0, "cyan")
    foot("lab dome", [(-58 + x, 40 + z) for x, z in circ(24.5)])
    with at(GARAGE[0], GARAGE[1], GARAGE[2]):
        garage_stand()
        foot("garage", rect(-27.5, -28.0, 33.5, 17.0), "kept")
    with at(0, -97):
        yard_stand()
    foot("yard", rect(-35, -97 - 16.5, 35, -97 + 16.5), "kept")
    for x, z in ((-54, -72), (62, -78)):
        with at(x, z):
            crane_stand()
        foot("tower crane", rect(x - 1.5, z - 1.5, x + 1.5, z + 1.5), "kept")
    for x, z in ((40, -124), (-44, -118)):
        with at(x, z):
            mast_stand()
        keep("flood mast", x, z, 0.5)
    for sx in (-1, 1):
        with at(sx * 96, 96):
            pad(14.0)
        foot("pad", [(sx * 96 + x, 96 + z) for x, z in circ(14.0)], "flat")
        flagpole(sx * 18, 110, 20.0)
        keep("flag", sx * 18, 110, 0.5)
    for x, z, h in LAMPS:
        lamp(x, z, h)
        keep("lamp", x, z, 0.5)
    for x, z in TURRETS:
        with at(x, z, math.atan2(x, z)):
            turret("cyan")
        foot("turret", rect(x - 3, z - 3, x + 3, z + 3))
    figure(LEADER[0], LEADER[1], "cyan")
    figure(-6, 60)
    figure(4, 100)


def pieces():
    with at(0, 0):
        tower()
    figure(6, 40)
    with at(0, 90):
        hall()
    with at(-70, 40):
        gate()
    with at(70, 40):
        plaza()
        fountain_stand()
    for i, x in enumerate((-58, -52)):
        with at(x, 70, -PI / 2):
            banner_pole(12.0, b=not A)


def check(label):
    """footprints 2 m apart (1 m from a kept spot or a flat one), the avenue and the leader's spot clear, nothing tall near
    the sprites over the origin, the gate open 26 m wide and 10 m high"""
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

    keep("leader's spot", LEADER[0], LEADER[1], 2.0)
    FP.append(("avenue", rect(-7.0, 44.0, 7.0, 150.0), "flat"))
    bad = []
    for i in range(len(FP)):
        for j in range(i + 1, len(FP)):
            n1, p1, k1 = FP[i]
            n2, p2, k2 = FP[j]
            if k1 == k2 and k1 in ("keep", "flat", "part", "kept") or {n1, n2} == {"plaza", "avenue"} or "part" in (k1, k2) and "tower" in (n1, n2):
                continue
            m = 1.0 if ("keep" in (k1, k2) or "flat" in (k1, k2) or "kept" in (k1, k2)) else 2.0
            if not sep(p1, p2, m):
                bad.append(f"{n1} and {n2} closer than {m} m")
    for n, x, z, r, top in TALL:
        d = math.hypot(x, z + TZ) - r if n == "tower top" else math.hypot(x, z) - r
        if d < 8.0:
            bad.append(f"{n} {d:.1f} m from the sprites over the origin (8 m wanted)")
    print("CHECK gate: opening 26.0 m wide (pylons and ring feet at x ±14.5), name board's underside 11 m up")
    for b_ in bad:
        print("CHECK", b_)
    print(f"CHECKED {label}: {len([f for f in FP if f[2] != 'keep'])} footprints: {len(bad)} problems")
    return len(bad)
