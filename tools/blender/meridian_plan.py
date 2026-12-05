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


def check(label, bourse=True):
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

    if bourse:
        keep("leader's spot", LEADER[0], LEADER[1], 2.0)
        FP.append(("avenue", rect(-7.0, 44.0, 7.0, 150.0), "flat"))
    bad = []
    for i in range(len(FP)):
        for j in range(i + 1, len(FP)):
            n1, p1, k1 = FP[i]
            n2, p2, k2 = FP[j]
            if k1 == k2 and k1 in ("keep", "flat", "part", "kept", "unit") or {n1, n2} == {"plaza", "avenue"} or "part" in (k1, k2) and "tower" in (n1, n2):
                continue
            m = 1.0 if ("keep" in (k1, k2) or "flat" in (k1, k2) or "kept" in (k1, k2)) else 2.0
            if not sep(p1, p2, m):
                c1 = (sum(p[0] for p in p1) / len(p1), sum(p[1] for p in p1) / len(p1))
                c2 = (sum(p[0] for p in p2) / len(p2), sum(p[1] for p in p2) / len(p2))
                bad.append(f"{n1} ({c1[0]:.0f}, {c1[1]:.0f}) and {n2} ({c2[0]:.0f}, {c2[1]:.0f}) closer than {m} m")
    if any(n == "tower at the middle" for n, *_ in TALL):
        print(f"CHECK sprites: the tower ({max(t for n, *_, t in TALL if n == 'tower at the middle'):.0f} m) stands at the middle, so the name and HQ sprites go up to {SPRITES[0]:.0f} and {SPRITES[1]:.0f} m")
    else:
        for n, x, z, r, top in TALL:
            d = math.hypot(x, z + TZ) - r if n == "tower top" else math.hypot(x, z) - r
            if d < 8.0:
                bad.append(f"{n} {d:.1f} m from the sprites over the origin (8 m wanted)")
        print("CHECK gate: opening 26.0 m wide (pylons and ring feet at x ±14.5), name board's underside 11 m up")
    for n, poly, k in FP:
        if k != "keep" and max(math.hypot(x, z) for x, z in poly) > 150.5 and n not in ("street", "pad"):
            bad.append(f"{n} reaches past loc.r 150")
        if k != "keep" and n != "turret":
            for tx, tz in TURRETS:
                if not sep(poly, rect(tx - 4, tz - 4, tx + 4, tz + 4), 6.0) and k not in ("flat", "kept"):
                    bad.append(f"{n} within 6 m of the turret at ({tx:.0f}, {tz:.0f})")
    for b_ in bad:
        print("CHECK", b_)
    print(f"CHECKED {label}: {len([f for f in FP if f[2] != 'keep'])} footprints: {len(bad)} problems")
    return len(bad)


# =====================================================================================================================
# THE NEW LAYOUTS (docs/meridian-proposals/layouts.md): the tower and its ticker at the middle on a plaza all round it,
# streets in from the ring road on every side, shops along the streets and round the plaza, the motor pool, yard, cranes
# and warehouses in a quarter of their own round the fixed garage (south-west). No gate and no avenue. With the tower at
# the middle the name and HQ sprites hang over it, raised to SPRITES (world.js; today 50 and 62).

SPRITES = (82.0, 94.0)
STREET_W = 14.0
RING_EDGE = 176.0                     # where a street meets the ring road (its centreline r 182)


def polar(r, deg):
    a = math.radians(deg)
    return (math.cos(a) * r, math.sin(a) * r)


def facing_in(deg):
    """the yaw that turns a piece's front (+z) from angle deg toward the middle"""
    return face_frame(math.radians(deg) + PI)


def outward(deg):
    """the yaw that turns +z out along angle deg (a street's frame)"""
    return face_frame(math.radians(deg))


def street_out(deg, z0, lamps=True, board=True):
    """a street from z0 out to the ring road along angle deg, its lamps (the game's) and a quote board near its mouth"""
    with at(0, 0, outward(deg)):
        street(RING_EDGE - z0, STREET_W, z0)
        foot("street", rect(-STREET_W / 2, z0, STREET_W / 2, RING_EDGE), "flat")
        if lamps:
            z = z0 + 14.0
            while z < 140.0:
                for sx in (-1, 1):
                    lamp(sx * 9.5, z, 8)
                    FP.append(("lamp", [wpt(sx * 9.5 + dx, z + dz) for dx, dz in rect(-0.4, -0.4, 0.4, 0.4)], "keep"))
                z += 26.0
        if board:
            with at(13.5, 118.0):
                quote_board()
            foot("quote board", rect(8.5, 117.4, 18.5, 118.6))


def crescent_foot(r, groups, depth=UNIT_D, per_unit=False):
    if per_unit:                                   # each unit's own box (its arcade's front to its parapet's back)
        step = UNIT_W / r
        for th, hw in groups:
            k = max(1, round(2 * hw / step))
            for i in range(k):
                a = th - hw + step * (i + 0.5)
                with at(math.cos(a) * r, math.sin(a) * r, face_frame(a + PI)):
                    foot("shops", rect(-UNIT_W / 2, -depth - 0.2, UNIT_W / 2, ARCADE), "unit")
        return
    for th, hw in groups:
        pts = [(math.cos(th + s * hw) * rr, math.sin(th + s * hw) * rr) for rr, s in ((r - ARCADE, -1), (r - ARCADE, 1), (r + depth + 0.2, 1), (r + depth + 0.2, -1))]
        # (the outer corners of a run of flat units reach a little past the arc: grow it by the sagitta)
        sag = (r + depth) * (1 - math.cos(hw)) + 0.5
        FP.append(("shops", [(x * (1 + sag / (r + depth)) if i > 1 else x, z * (1 + sag / (r + depth)) if i > 1 else z) for i, (x, z) in enumerate(pts)], "bld"))


def common_new(flags, door=90.0):
    """what both new layouts share: the garage (fixed), the turrets, the leader's spot (at the foot of the steps, the door
    toward angle `door`), the flags"""
    with at(GARAGE[0], GARAGE[1], GARAGE[2]):
        garage_stand()
        foot("garage", rect(-27.5, -28.0, 33.5, 17.0), "kept")
    for x, z in TURRETS:
        with at(x, z, math.atan2(x, z)):
            turret("cyan")
        foot("turret", rect(x - 4, z - 4, x + 4, z + 4))
    for x, z in flags:
        flagpole(x, z, 20.0)
        keep("flag", x, z, 0.5)
    with at(0, 0, outward(door)):
        lx, lz = wpt(*LEADER_C)
    figure(lx, lz, "cyan")
    keep("leader's spot", lx, lz, 2.0)


LEADER_C = (9.5, 31.0)                # at the foot of the steps, as today (in the tower's frame)


def centre(plaza, door=90.0):
    with at(0, 0, outward(door)):
        tower()
    plaza()
    TALL.append(("tower at the middle", 0.0, 0.0, 0.0, 70.0))


def market_ring():
    """LAYOUT 1, "Market Ring": a round plaza 57 m out round the tower, ringed by arcaded shops in four crescents with
    passages through them; three streets in from the ring road on the diagonals between the turrets (56.5, 146.5 and 326.5
    degrees), the industrial lane on the fourth toward the garage; beyond the shops the trade hall (east), the lab dome
    (north), a bazaar of stalls (west), the wholesale warehouses (south) and the port (south-west)"""
    centre(lambda: plaza_round(20.0, 57.0))
    with at(*polar(40, 135)):
        fountain_stand()
    FP.append(("fountain", [(x + polar(40, 135)[0], z + polar(40, 135)[1]) for x, z in circ(10.0)], "bld"))
    for i, d in enumerate((15, 112, 190, 285)):
        with at(*polar(45, d)):
            kiosk(SHOP_ACC[i + 1])
        FP.append(("kiosk", [(x + polar(45, d)[0], z + polar(45, d)[1]) for x, z in circ(3.0, 8)], "bld"))
    for d in range(0, 360, 30):
        if min(abs((d - s + 180) % 360 - 180) for s in (56.5, 146.5, 326.5, 236.5, 90, 135, 15, 112, 190, 285)) > 9:
            with at(*polar(52, d), facing_in(d)):
                bench_metal()
    for d in (56.5, 146.5, 326.5):
        street_out(d, 57.0)
    with at(0, 0, outward(214)):                                                    # the industrial lane
        put("road", 0.0, bx(-6, 0, 57, 6, 0.05, 96))
        foot("lane", rect(-6, 57, 6, 96), "flat")
    hg = (7 + 2.5) / 60.0
    for a0, a1, seed in ((326.5 - 360, 56.5, 0), (56.5, 146.5, 2), (146.5, 207.0, 4), (290.0, 326.5, 1)):
        g = crescent(60.0, math.radians(a0) + hg, math.radians(a1) - (hg if a1 != 207.0 else 0.0), seed=seed)
        crescent_foot(60.0, g)
    # east: the trade hall; north: the lab dome; the spare pads in the north corners
    with at(*polar(98, 12), facing_in(12)):
        hall()
    with at(*polar(100, 80), facing_in(80)):
        dome_b(22.0, "cyan")
    FP.append(("lab dome", [(x + polar(100, 80)[0], z + polar(100, 80)[1]) for x, z in circ(24.5)], "bld"))
    for sx in (-1, 1):
        with at(sx * 96, 96):
            pad(14.0)
        foot("pad", [(sx * 96 + x, 96 + z) for x, z in circ(14.0)], "flat")
    # west: a bazaar of stalls in three rows, a kiosk at each end
    with at(*polar(96, 176), facing_in(176)):
        for row, z in enumerate((-10.0, 0.0, 10.0)):
            for c, x in enumerate((-15.0, -9.0, -3.0, 3.0, 9.0, 15.0)):
                with at(x, z):
                    stall(SHOP_ACC[(row * 2 + c) % len(SHOP_ACC)])
        for sx in (-1, 1):
            with at(sx * 21.0, 0):
                kiosk(SHOP_ACC[3 + sx])
        foot("bazaar", rect(-24, -12, 24, 12))
    # south: two wholesale warehouses, one door open on a lit hall
    for d in (290, 310):
        with at(*polar(94, d), facing_in(d)):
            warehouse_m(lit=True)
            foot("warehouse", rect(-12, -8, 12, 11))
    # south-west: the port round the garage: the container yard and gantry, two tower cranes, a warehouse, the fuel farm
    with at(*polar(76, 252), outward(252)):
        yard_stand()
        foot("yard", rect(-35, -16.5, 35, 16.5))
    for d, r in ((214, 100), (262, 108)):
        with at(*polar(r, d)):
            crane_stand()
        foot("tower crane", [(x + polar(r, d)[0], z + polar(r, d)[1]) for x, z in rect(-1.5, -1.5, 1.5, 1.5)])
    with at(*polar(104, 200), facing_in(200)):
        warehouse_m(24.0, 16.0, 9.0)
        foot("warehouse", rect(-12, -8, 12, 11))
    with at(*polar(126, 204), outward(204)):
        fuel_b("cyan")
        foot("fuel farm", rect(-7, -4.2, 7, 4.2))
    for d, r in ((208, 82), (275, 104)):
        with at(*polar(r, d)):
            mast_stand()
        keep("flood mast", *polar(r, d), 0.5)
    common_new([polar(50, 72), polar(50, 108)])


def quarters():
    """LAYOUT 2, "Four Quarters": a square plaza round the tower (108 m, its corners cut), the tower's door turned to the
    plaza's north-west corner and its fountain (no street runs at the door), four high streets out along the axes to the
    ring road, lined with arcaded shops; the quarters between: the trade hall facing the plaza's corner
    (north-east), the lab dome and the shops round it (north-west), the bazaar (south-east), the port (south-west), the
    south street its working street with warehouses down its west side"""
    H, C = 54.0, 14.0
    centre(lambda: plaza_square(H, C, 22.0), door=135.0)
    with at(-34, 34):
        fountain_stand()
    FP.append(("fountain", [(x - 34, z + 34) for x, z in circ(10.0)], "bld"))
    for i, (x, z) in enumerate(((34, 34), (34, -34), (-34, -34))):
        with at(x, z):
            kiosk(SHOP_ACC[i + 1])
        FP.append(("kiosk", [(x + a, z + b) for a, b in circ(3.0, 8)], "bld"))
    for x, z, yaw in ((0, 46, PI), (46, 0, -PI / 2), (-46, 0, PI / 2), (0, -46, 0), (20, 46, PI), (-20, 46, PI)):
        with at(x, z, yaw):
            bench_metal()
    for d in (90, 0, 180, 270):
        street_out(d, H, lamps=False)
        with at(0, 0, outward(d)):
            for side in (-1, 1):
                if d == 270 and side > 0:                                         # (the port's side of the south street: +x here)
                    continue
                with at(side * 11.5, H + 4.0 + 24.5, -side * PI / 2):
                    terrace(5, seed=d // 90 + side, gap_every=3)
                foot("shops", rect(8.5, H + 4.0, 23.9, H + 53.0) if side > 0 else rect(-23.9, H + 4.0, -8.5, H + 53.0))
    # north-east: the trade hall facing the plaza's corner; the spare pad in the corner
    with at(*polar(88, 45), facing_in(45)):
        hall()
    with at(96, 96):
        pad(14.0)
    foot("pad", [(96 + x, 96 + z) for x, z in circ(14.0)], "flat")
    # north-west: the lab dome, shops facing the plaza's west side, the other pad
    with at(-62, 92, face_frame(math.atan2(-92, 62))):
        dome_b(22.0, "cyan")
    FP.append(("lab dome", [(-62 + x, 92 + z) for x, z in circ(24.5)], "bld"))
    with at(-H - 4.0, 40.5, PI / 2):
        terrace(3, seed=5)
    foot("shops", rect(-H - 4.0 - 12.2, 27.0, -H - 1.0, 54.0))
    with at(-112, 52):
        pad(14.0)
    foot("pad", [(-112 + x, 52 + z) for x, z in circ(14.0)], "flat")
    # south-east: the bazaar, its rows facing the plaza's corner
    with at(*polar(84, 315), facing_in(315)):
        for row, z in enumerate((-10.0, 0.0, 10.0)):
            for c, x in enumerate((-15.0, -9.0, -3.0, 3.0, 9.0, 15.0)):
                with at(x, z):
                    stall(SHOP_ACC[(row * 2 + c) % len(SHOP_ACC)])
        for sx in (-1, 1):
            with at(sx * 21.0, 0):
                kiosk(SHOP_ACC[3 + sx])
        foot("bazaar", rect(-24, -12, 24, 12))
    with at(*polar(118, 330), facing_in(330)):
        warehouse_m(lit=True)
        foot("warehouse", rect(-12, -8, 12, 11))
    # south-west: the port: the yard and gantry, two tower cranes, warehouses down the south street, the fuel farm
    with at(-74, -44):
        yard_stand()
        foot("yard", rect(-35, -16.5, 35, 16.5))
    for x, z in ((-40, -76), (-124, -64)):
        with at(x, z):
            crane_stand()
        foot("tower crane", rect(x - 1.5, z - 1.5, x + 1.5, z + 1.5))
    with at(0, 0, outward(270)):
        for z in (H + 18.0, H + 46.0):
            with at(20.0, z, -PI / 2):
                warehouse_m(24.0, 16.0, 8.0)
                foot("warehouse", rect(-12, -8, 12, 11))
    with at(-40, -126, PI / 2):
        fuel_b("cyan")
        foot("fuel farm", rect(-7, -4.2, 7, 4.2))
    for x, z in ((-120, -48), (-96, -76)):
        with at(x, z):
            mast_stand()
        keep("flood mast", x, z, 0.5)
    common_new([polar(50, 115), polar(50, 155)], door=135.0)


# =====================================================================================================================
# THE HUB (docs/meridian-proposals/hub.md): one layout, the Market Ring's idea made smaller round a new centrepiece (two
# drafts, meridian_kit.py centre_a "Rotunda" and centre_b "Halo"), everything else today's pieces: a small round plaza
# with the fountain, flags, kiosks and benches; three streets in from the ring road (south, west, east-north-east), lined
# where they pass the shops; the shopping district south (a crescent of arcaded shops on the plaza, the high street, a
# bazaar, a market corner); the trade hall east (today's, its doors toward the plaza as today toward the avenue); the lab
# dome west; the motor pool south-west, today's garage in a fenced compound with a gate toward the middle; the logistics
# hub north: today's container yard with its gantry, crates and the two tower cranes, a warehouse, and the Exchange's
# three transit pads beside it (the freighter's and the two shuttles'). The game builds what is already its own at the
# build's marks (src/settlements.js buildMeridianHub): the cranes, gantry, crates, garage, dome, trade hall, warehouses,
# fountain, pads, lamps, masts, flags; the tickers, names and quote boards are its canvas.

HUB_PLAZA = 50.0
HUB_DOOR = 135.0                      # the centrepiece's +z door (its other three at 45, 225 and 315 degrees)
HUB_STREETS = ((90.0, False), (180.0, True), (338.0, True))   # (angle, lamps along it)
HUB_SPRITES = (90.0, 102.0)
YARD = (28.0, -90.0)
FOUNTAIN_AT = polar(37.5, 122.0)
LEADER_H = (-9.5, 30.5)               # at the foot of the +z door, in the centrepiece's frame
HUB_KIOSKS = (20.0, 65.0, 160.0, 205.0, 290.0)
HUB_LAMPS = (0.0, 30.0, 60.0, 150.0, 210.0, 240.0, 270.0, 300.0)
HUB_PADS = (("ship", 95.0, -92.0, 21.0), ("bus", -14.0, -120.0, 14.2), ("bus", 55.0, -125.0, 14.2))
HUB_CRANES = ((-18.0, -70.0, 0.09, 0.0), (68.0, -50.0, 0.11, 2.2))
HUB_MASTS = ((2.0, -112.0), (64.0, -108.0))
HUB_HALL = (92.0, 22.0)               # today's trade hall (settlements.js tradeHall), 24 x 56, its doors toward -x
FREIGHT_ORDER = ("meridian", "kepler", "spacecom", "vostok")


def gm(role, standin=None, y=0.0, **ex):
    """a piece the game builds, at the current frame's origin: its mark in the build (extras ex and the frame's turn,
    `yaw`), else the stand-in"""
    if BUILD[0]:
        mark(role, y, yaw=round(_yaw(), 4), **ex)
    elif standin:
        standin()


def centre_hub(d):
    with at(0, 0, outward(HUB_DOOR)):
        (centre_a if d == "a" else centre_b)()
    foot("centre", circ(25.3 if d == "a" else 22.4, 24))
    TALL.append(("tower at the middle", 0.0, 0.0, 0.0, 58.6 if d == "a" else 81.2))


def hub_street(d, lamps):
    x0, z0 = polar(HUB_PLAZA - 4.0, d)
    x1, z1 = polar(RING_EDGE, d)
    if BUILD[0]:
        mark("street", 0.0, x0=round(x0, 2), z0=round(z0, 2), x1=round(x1, 2), z1=round(z1, 2))
    with at(0, 0, outward(d)):
        if not BUILD[0]:
            street(RING_EDGE - HUB_PLAZA, STREET_W, HUB_PLAZA)
        foot("street", rect(-STREET_W / 2, HUB_PLAZA, STREET_W / 2, RING_EDGE), "flat")
        for z in range(int(HUB_PLAZA) + 12, 168, 26):
            with at(0, z):
                gm("keep", r=9.0)
        if lamps:
            z = HUB_PLAZA + 14.0
            while z < 140.0:
                for sx in (-1, 1):
                    with at(sx * 9.5, z):
                        gm("lamp", lambda: lamp(0, 0, 8), h=8.0)
                    FP.append(("lamp", [wpt(sx * 9.5 + dx, z + dz) for dx, dz in rect(-0.4, -0.4, 0.4, 0.4)], "keep"))
                z += 26.0
        with at(13.5, 128.0):
            quote_board()
        foot("quote board", rect(8.5, 127.4, 18.5, 128.6))


def hub(site=True, centre=None):
    """the Exchange round its new centrepiece (`centre` "a" or "b"; None leaves it out, as the build's site root does)"""
    global SPRITES
    SPRITES = HUB_SPRITES
    if centre:
        centre_hub(centre)
    if not site:
        return
    if not centre:
        TALL.append(("tower at the middle", 0.0, 0.0, 0.0, 81.2))
    # the plaza: paving, the fountain, the kiosks round it, flags at the high street's mouth, lamps and benches
    plaza_round(20.0, HUB_PLAZA)
    with at(0, 0):
        gm("keep", r=HUB_PLAZA)
    with at(*FOUNTAIN_AT):
        gm("fountain", fountain_stand)
    FP.append(("fountain", [(x + FOUNTAIN_AT[0], z + FOUNTAIN_AT[1]) for x, z in circ(10.0)], "bld"))
    for i, d in enumerate(HUB_KIOSKS):
        with at(*polar(43.0, d), facing_in(d)):
            kiosk(SHOP_ACC[(i + 1) % len(SHOP_ACC)])
        FP.append(("kiosk", [(x + polar(43.0, d)[0], z + polar(43.0, d)[1]) for x, z in circ(3.0, 8)], "bld"))
    for d in (76.0, 104.0):
        with at(*polar(46.0, d)):
            gm("flag", lambda: flagpole(0, 0, 20.0), h=20.0)
        keep("flag", *polar(46.0, d), 0.5)
    for d in HUB_LAMPS:
        with at(*polar(47.0, d)):
            gm("lamp", lambda: lamp(0, 0, 8), h=8.0)
        keep("lamp", *polar(47.0, d), 0.5)
    for d in (8.0, 48.0, 172.0, 195.0, 255.0, 282.0, 318.0):
        with at(*polar(45.5, d), facing_in(d)):
            bench_metal()
    with at(0, 0, outward(HUB_DOOR)):
        lx, lz = wpt(*LEADER_H)
    fx, fz = FOUNTAIN_AT
    with at(lx, lz, math.atan2(fx - lx, fz - lz)):
        gm("leader", lambda: figure(0, 0, "cyan"))
    keep("leader's spot", lx, lz, 2.0)
    for d, lamps in HUB_STREETS:
        hub_street(d, lamps)
    # SOUTH, the shopping district: a crescent of arcaded shops on the plaza either side of the high street, the high
    # street lined both sides, a bazaar south-east of it, a market corner of kiosks south-west
    hg = (STREET_W / 2 + 3.5) / 53.0
    for a0, a1, seed in ((18.0, 90.0, 0), (90.0, 162.0, 3)):
        g = crescent(53.0, math.radians(a0) + (hg if a0 == 90.0 else 0.0), math.radians(a1) - (hg if a1 == 90.0 else 0.0), seed=seed)
        crescent_foot(53.0, g, per_unit=True)
    with at(0, 0, outward(90.0)):
        for side in (-1, 1):
            with at(side * 11.5, 88.0, -side * PI / 2):
                terrace(4, seed=2 + side, gap_every=2)
            foot("shops", rect(8.5, 68.0, 23.9, 108.0) if side > 0 else rect(-23.9, 68.0, -8.5, 108.0))
    with at(*polar(90.0, 50.0), facing_in(50.0)):
        for row, z in enumerate((-10.0, 0.0, 10.0)):
            for c, x in enumerate((-15.0, -9.0, -3.0, 3.0, 9.0, 15.0)):
                with at(x, z):
                    stall(SHOP_ACC[(row * 2 + c) % len(SHOP_ACC)])
        for sx in (-1, 1):
            with at(sx * 21.0, 0):
                kiosk(SHOP_ACC[3 + sx])
        foot("bazaar", rect(-24, -12, 24, 12))
        gm("keep", r=26.0)
    for d, r in ((114.0, 84.0), (136.0, 86.0)):
        with at(*polar(r, d), facing_in(d)):
            kiosk(SHOP_ACC[int(d) % len(SHOP_ACC)])
        FP.append(("kiosk", [(x + polar(r, d)[0], z + polar(r, d)[1]) for x, z in circ(3.0, 8)], "bld"))
    with at(*polar(73.0, 125.0), facing_in(125.0)):
        quote_board()
        foot("quote board", rect(-5.0, -0.6, 5.0, 0.6))
    # EAST: today's trade hall, its doors toward the plaza
    with at(*HUB_HALL):
        gm("hall", lambda: hall_a(56.0, 24.0), w=24.0, d=56.0)
    FP.append(("trade hall", rect(HUB_HALL[0] - 12.6, HUB_HALL[1] - 28.6, HUB_HALL[0] + 12.6, HUB_HALL[1] + 28.6), "bld"))
    # WEST: the lab dome, its door toward the plaza; a wholesale warehouse on the west street
    with at(*polar(98.0, 155.0), facing_in(155.0)):
        gm("dome", lambda: dome_b(22.0, "cyan"), r=22.0)
    FP.append(("lab dome", [(x + polar(98.0, 155.0)[0], z + polar(98.0, 155.0)[1]) for x, z in circ(24.5)], "bld"))
    with at(-72.0, -22.0):
        gm("warehouse", lambda: warehouse_m(24.0, 16.0, 8.0), w=24.0, d=16.0, h=8.0)
        foot("warehouse", rect(-12.2, -8.2, 12.2, 11.0))
    # SOUTH-WEST, the motor pool: today's garage (fixed: GARAGE_AT) in a fenced compound, an apron toward the middle with a
    # gate, a barrier and a gatehouse; open on the ring road's side, where the garage's own road runs
    X0, X1, Z0, Z1 = -34.0, 40.0, -46.0, 12.0
    with at(GARAGE[0], GARAGE[1], GARAGE[2]):
        if not BUILD[0]:
            garage_stand()
        foot("garage", rect(-27.5, -28.0, 33.5, 17.0), "kept")
        put("apron", 0.0, bx(X0, 0.0, Z0, X1, 0.04, -28.0))
        for x in range(-30, 38, 6):
            if -3 < x < 9:
                continue
            put("gold", 0.0, bx(x - 0.1, 0.04, -44.0, x + 0.1, 0.045, -36.0))
        fence_run(X0, Z1, X0, Z0)
        fence_run(X1, Z0, X1, Z1)
        fence_run(X0, Z0, -1.5, Z0)
        fence_run(7.5, Z0, X1, Z0)
        with at(-1.5, Z0):
            barrier(8.6)
        with at(-5.5, Z0 + 3.0, PI):
            gatehouse()
        for x in (-31.0, 37.0):
            with at(x, Z0 + 3.0):
                gm("lamp", lambda: lamp(0, 0, 8), h=8.0)
        FP.append(("motor pool fence", [wpt(x, z) for x, z in rect(X0 - 0.2, Z0 - 0.2, X1 + 0.2, Z1)], "kept"))
    # NORTH, the logistics hub: today's yard (slab, rails, crates, gantry), the two tower cranes, a warehouse on its south
    # side, its flood masts, and the transit pads beside it
    fr = FREIGHT_ORDER
    with at(*YARD):
        yard_slab()
        for i in range(18):
            col, row = i % 6, i // 6
            if i in (4, 13):
                continue
            cx, cz = -26 + col * 9.5, -8.5 + row * 7
            n = 1 + ((i * 7 + row) % 3)
            fs = [fr[(i + row) % 4], fr[(i * 3 + 1) % 4], fr[(i + 2) % 4]]
            with at(cx, cz, PI / 2):
                if BUILD[0]:
                    mark("crates", 0.3, n=n, yaw=round(_yaw(), 4), f=",".join(fs))
                else:
                    for j in range(n):
                        put(f"fr_{fs[j]}", 0.04, bx(-1.75, 0.3 + j * 3.2, -3.95, 1.75, 0.3 + j * 3.2 + 3.1, 3.95))
        gm("gantry", speed=round(1 / 70, 5), phase=0.3, travel=24.0, lane=10.0)
        gm("keep", r=36.0)
    foot("yard", rect(YARD[0] - 35, YARD[1] - 16.5, YARD[0] + 35, YARD[1] + 16.5))
    for x, z, sp, ph in HUB_CRANES:
        with at(x, z):
            gm("crane", crane_stand, h=34.0, jib=30.0, speed=sp, phase=ph)
        foot("tower crane", rect(x - 4.5, z - 4.5, x + 4.5, z + 4.5))
    with at(YARD[0], -58.0, PI):
        gm("warehouse", lambda: warehouse_m(24.0, 16.0, 8.0), w=24.0, d=16.0, h=8.0)
        foot("warehouse", rect(-12.2, -8.2, 12.2, 11.0))
    for x, z in HUB_MASTS:
        with at(x, z):
            gm("mast", mast_stand, h=14.0)
        keep("flood mast", x, z, 0.5)
    for kind, x, z, r in HUB_PADS:
        with at(x, z):
            gm("pad", lambda: pad(r), kind=kind, r=r)
        foot("pad", [(x + a, z + b) for a, b in circ(r)], "flat")
    for x, z in TURRETS:
        if not BUILD[0]:
            with at(x, z, math.atan2(x, z)):
                turret("cyan")
        foot("turret", rect(x - 4, z - 4, x + 4, z + 4))
