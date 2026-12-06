# The Helium-3 Exchange's plan (docs/helium-proposals): where the works, the drive, the plaza and the office stand, in the
# place's frame (x east, z south; angles from +x toward +z, so 90 is south). loc.r 110, the ring road's centreline at 142
# (loc.r + 32, traffic.js), two turrets on the defence ring at 95 m (locations.js defenseSpots), the name sign 50 m over
# the origin (world.js).
#
#   north-west   the mine: the bank in two benches, the bucket-wheel excavator biting its toe
#   north        the crusher house the ore conveyor climbs to, the refinery hall, two stacks, the radiator field
#   north-east   the cold boxes, the derrick
#   east         the four Horton spheres, pipe racks from the cold boxes to them and on to the filling shed
#   middle south the land-trains' pit stop off the haul road: its two bays, the gantry, the stackers' yard
#   south-east   the haul road in from the ring (46 degrees), the filling shed with its canister racks on one side, the
#                container yard under the tower crane on the other
#   south        the transit pads (the freighter's, two shuttles')
#   south-west   the drive in from the ring (160 degrees) to the plaza with the He-3 monument; along it the office, the
#                "Ledger", facing the drive, and the car park across from it
#
#   helium(site, office)  site: everything but the office; office: the office at its spot
#   check(label)          every footprint 2 m from every other (1 m from a flat or kept one), inside loc.r (pads and roads
#                         excepted; the office to 117.5), 6 m off the turrets, nothing tall within 8 m of the name sign
#                         over the origin
#
# exec() it after helium_kit.py, with BUILD set (marks are written only then).

import math
from mathutils import Vector

HE_R = 110.0
HE_RING_EDGE = 135.0                   # where a road meets the ring (its centreline r 142)
HE_TURRETS = [(math.cos(0.2 + i * PI) * 95, math.sin(0.2 + i * PI) * 95) for i in range(2)]
HE_SPRITE = 50.0
DRIVE, HAUL = 160.0, 46.0              # the drive (to the plaza and the office) and the haul road (to the shed and yard)
PLAZA_AT = (30.0, 13.0)                # along the drive: its distance out, its radius
OFFICE_AT = (32.0, 79.0)                               # in the drive's frame (x across toward 70 degrees, z out), facing it;
                                                       # clear of the stacker yard, its far end at r 117 (as the pads')
BANK = (-60.0, -56.0, 20.0, 11.0)      # x, z, R, H
EXC_D = 42.5                           # the excavator's distance from the bank's middle (toward 37 degrees)
EXC_S = 1.35                           # the excavator's scale
CRUSHER = (2.0, -72.0, 11.0)
REFINERY = (32.0, -72.0)
STACKS = ((20.0, -90.0, 32.0, 1.8), (30.0, -92.0, 26.0, 1.5))
SILOS = (-19.0, -74.0)
SUBSTATION = (70.0, 3.0)
RADIATORS = ((-32.0, -90.0), (-12.0, -90.0))
COLD = (64.0, -60.0)
DERRICK = (66.0, -30.0)
SPHERES = ((34.0, -4.0), (53.0, -4.0), (34.0, 15.0), (53.0, 15.0))
RACK_A = ((52.0, -56.0), (52.0, -44.0), (43.5, -44.0), (43.5, -16.0))
RACK_B = ((43.5, 27.0), (52.0, 27.0))
SHED_AT = (26.0, 74.0)                 # in the haul road's frame, facing it
RACKS_AT = ((11.5, 66.0), (11.5, 82.0))
HE_PADS = (("ship", 8.0, 97.0, 21.0), ("bus", -34.0, 100.0, 14.2), ("bus", 44.0, 104.0, 14.2))
HE_MASTS = ((-40.0, -22.0), (14.0, -48.0))
HE_STREET_W = 14.0
FREIGHT_HE = ("meridian", "meridian", "kepler", "spacecom")

FP = []                                # (name, corners [(x, z)], kind)
TALL = []                              # (name, x, z, r, top)


def wpt(x, z):
    v = _M[-1] @ Vector((x, 0, z))
    return (v.x, v.z)


def foot(name, pts, kind="bld"):
    FP.append((name, [wpt(x, z) for x, z in pts], kind))


def circ(r, n=16):
    return [(math.sin(TAU * i / n) * r, math.cos(TAU * i / n) * r) for i in range(n)]


def polar(r, deg):
    a = math.radians(deg)
    return (math.cos(a) * r, math.sin(a) * r)


def outward(deg):
    return face_frame(math.radians(deg))


def gm(role, y=0.0, **ex):
    """a piece the game builds, at the current frame's origin: its mark (extras ex and the frame's turn, `yaw`)"""
    if BUILD[0]:
        mark(role, y, yaw=round(_yaw(), 4), **ex)


def road(deg, z0, lamps=True, lamp0=None):
    """a road from z0 out to the ring along deg: the game's paved road (a `street` mark), kept clear, lamps both sides
    (from lamp0, 14 m in if not given)"""
    x0, z0w = polar(z0, deg)
    x1, z1w = polar(HE_RING_EDGE, deg)
    if BUILD[0]:
        mark("street", 0.0, x0=round(x0, 2), z0=round(z0w, 2), x1=round(x1, 2), z1=round(z1w, 2))
    with at(0, 0, outward(deg)):
        foot("road", rect(-HE_STREET_W / 2, z0, HE_STREET_W / 2, HE_RING_EDGE), "flat")
        for z in range(int(z0) + 10, 136, 22):
            with at(0, z):
                gm("keep", r=8.0)
        if lamps:
            z = lamp0 or z0 + 14.0
            while z < HE_RING_EDGE - 8:
                for sx in (-1, 1):
                    with at(sx * 9.0, z):
                        gm("lamp", h=8.0)
                        foot("lamp", rect(-0.4, -0.4, 0.4, 0.4), "keep")
                z += 24.0


def office():
    with at(0, 0, outward(DRIVE)):
        ox, oz = OFFICE_AT
        fx = ox - 16.5 + 0.5                                           # the forecourt, from the drive to the office's front
        with at(0, oz):
            put("pave2", 0.02, bx(HE_STREET_W / 2 + 0.2, 0, -28.0, fx, 0.06, 28.0))
            put("cyan", 0.0, bx(HE_STREET_W / 2 + 0.2, 0.06, -28.0, HE_STREET_W / 2 + 0.5, 0.07, 28.0))
            with at((HE_STREET_W / 2 + fx) / 2, 0):
                if BUILD[0]:
                    mark("keep", 0.0, r=8.0)
        with at(ox, oz, -PI / 2):
            ledger()
            foot("office", rect(-29.0, -13.0, 29.0, 16.5))
            TALL.append(("office", *wpt(0, 0), 25.0, 64.0))


def helium(site=True, office_=False):
    if office_:
        office()
    if not site:
        return
    # ---- the mine: the bank, the excavator biting its toe, the conveyor up to the crusher ----
    bx_, bz_, R, H = BANK
    with at(bx_, bz_):
        bank(R, H)
    foot("bank", [(bx_ + x, bz_ + z) for x, z in circ(R, 20)])
    ux, uz = 0.8, 0.6
    ex, ez = bx_ + ux * EXC_D, bz_ + uz * EXC_D
    with at(ex, ez, math.atan2(-ux, -uz)), scaled(EXC_S):
        excavator()
        foot("excavator", rect(-4.7, -18.0, 4.7, 7.0))
        foot("excavator wheel", rect(-4.0, 13.0, 1.0, 26.0), "part")
        tail = wpt(-11.5, -1.5)
        tail_y = 3.9 * EXC_S - 0.7
        foot("discharge boom", rect(-12.2, -2.3, -3.0, -0.7), "part")
    cx, cz, ch = CRUSHER
    head = (cx, ch + 3.4, cz)
    mid = (tail[0] + (cx - tail[0]) * 0.4, 7.0, tail[1] + (cz - tail[1]) * 0.4)
    conveyor([(tail[0], tail_y, tail[1]), mid, head], skip_end=True)
    for (ax, ay, az), (bx2, by2, bz2) in (((tail[0], 0, tail[1]), mid), (mid, head)):
        with at(ax, az, math.atan2(bx2 - ax, bz2 - az)):
            L = math.hypot(bx2 - ax, bz2 - az)
            foot("conveyor", rect(-1.8, 0.0, 1.8, L - (5.5 if (bx2, bz2) == (head[0], head[2]) else 0.0)), "part")
    # ---- the plant: crusher, refinery, stacks, radiators, cold boxes ----
    with at(cx, cz):
        crusher(ch)
        foot("crusher", rect(-5.0, -5.0, 5.0, 5.0))
        foot("crusher stair", rect(-2.1, -8.3, 2.1, -4.9), "part")
        foot("gallery", rect(4.5, -1.4, 10.0, 1.4), "part")
    with at(*REFINERY):
        refinery(40.0, 18.0, 12.0)
        foot("refinery", rect(-20.6, -9.6, 22.4, 9.6))
    for x, z, h, r in STACKS:
        with at(x, z):
            stack(h, r)
            foot("stack", circ(r * 1.5 + 1.0, 12))
    with at(*SILOS):
        silos()
        foot("silos", rect(-10.4, -3.4, 10.4 + 0.9, 3.4))
    with at(SUBSTATION[0], SUBSTATION[1], PI / 2):
        substation()
        foot("substation", rect(-10.0, -6.0, 10.0, 6.0))
    for x, z in RADIATORS:
        with at(x, z):
            radiator(16.0, 8.0)
            foot("radiator", rect(-8.6, -1.2, 8.6, 1.2))
    with at(*COLD):
        cold_boxes()
        foot("cold boxes", rect(-7.0, -2.4, 7.0, 3.0))
        foot("cold boxes ladder", rect(5.0, 0.0, 7.0, 2.6), "part")
    # ---- the derrick, the spheres, the racks ----
    with at(*DERRICK):
        derrick()
        foot("derrick", rect(-9.4, -8.0, 8.0, 16.0))
    for x, z in SPHERES:
        with at(x, z):
            horton(6.5)
            foot("sphere", circ(8.1, 16))
    pipe_rack(RACK_A)
    pipe_rack(RACK_B)
    for pts in (RACK_A, RACK_B):
        for (ax, az), (bx2, bz2) in zip(pts, pts[1:]):
            with at(ax, az, math.atan2(bx2 - ax, bz2 - az)):
                foot("pipe rack", rect(-1.3, 0.0, 1.3, math.hypot(bx2 - ax, bz2 - az)), "part")
    # ---- the haul road, the filling shed and its racks, the yard, the crane ----
    road(HAUL, 50.0, lamp0=72.0)                                 # (from under the pit's slab)
    with at(0, 0, outward(HAUL)):
        with at(SHED_AT[0], SHED_AT[1], -PI / 2):
            filling_shed()
            foot("filling shed", rect(-14.5, -6.5, 14.5, 9.5))
        for x, z in RACKS_AT:
            with at(x, z, PI / 2):
                canister_rack()
                foot("canister rack", rect(-4.5, -1.2, 4.5, 1.2))
        with at(YARD_AT[0], YARD_AT[1], PI / 2):
            yard_pad(18.0, 18.0)
            foot("yard", rect(-9.0, -9.0, 9.0, 9.0), "flat")
            for i in range(6):
                col, row = i % 3, i // 3
                with at(-5.6 + col * 5.6, -4.0 + row * 8.0, PI / 2):
                    f = ",".join(FREIGHT_HE[(i + k) % 4] for k in range(3))
                    gm("crates", 0.3, n=1 + (i * 7 + row) % 3, f=f)
            with at(0, 0):
                gm("keep", r=10.0)
        with at(CRANE_AT[0], CRANE_AT[1]):
            gm("crane", h=30.0, jib=26.0, speed=0.1, phase=0.6)
            foot("tower crane", rect(-2.5, -2.5, 2.5, 2.5))
        with at(-15.0, 104.0, PI):
            quote_board()
            foot("quote board", rect(-5.0, -0.6, 5.0, 0.6))
    # ---- the drive, the plaza and its monument, the car park ----
    road(DRIVE, PLAZA_AT[0] + PLAZA_AT[1] - 4.0)
    with at(*polar(PLAZA_AT[0], DRIVE)):
        plaza_he(PLAZA_AT[1])
        foot("plaza", circ(PLAZA_AT[1], 24), "flat")
        monument()
        foot("monument", rect(-3.0, -3.0, 3.0, 3.0))
        TALL.append(("monument", *wpt(0, 0), 2.0, 10.4))
        gm("keep", r=PLAZA_AT[1])
        for k in range(4):
            with at(*polar(PLAZA_AT[1] + 1.5, DRIVE + 45 + 90 * k)):
                gm("lamp", h=8.0)
                foot("lamp", rect(-0.4, -0.4, 0.4, 0.4), "keep")
    with at(0, 0, outward(DRIVE)):
        with at(-21.0, 80.0, PI / 2):
            apron(30.0, 16.0, bays=6)
            foot("car park", rect(-15.0, -8.0, 15.0, 8.0), "flat")
            gm("keep", r=12.0)
        with at(15.5, 33.5, PI / 2):
            quote_board()
            foot("quote board", rect(-5.0, -0.6, 5.0, 0.6))
        for z in (46.0, 94.0):
            with at(11.0, z):
                gm("flag", h=18.0)
                foot("flag", rect(-0.5, -0.5, 0.5, 0.5), "keep")
    # ---- the pads, the masts ----
    for kind, x, z, r in HE_PADS:
        with at(x, z):
            gm("pad", kind=kind, r=r)
        FP.append(("pad", [(x + math.sin(TAU * i / 16) * r, z + math.cos(TAU * i / 16) * r) for i in range(16)], "bld"))
    for x, z in HE_MASTS:
        with at(x, z):
            gm("mast", h=14.0)
            foot("flood mast", rect(-0.8, -0.8, 0.8, 0.8))
    lively()


def check(label):
    def sep(P, Q, m):
        for poly in (P, Q):
            for i in range(len(poly)):
                ax, az = poly[i]
                bx_, bz = poly[(i + 1) % len(poly)]
                nx, nz = bz - az, -(bx_ - ax)
                ln = math.hypot(nx, nz)
                if ln < 1e-9:
                    continue
                nx, nz = nx / ln, nz / ln
                pa = [px * nx + pz * nz for px, pz in P]
                qa = [px * nx + pz * nz for px, pz in Q]
                if min(pa) - max(qa) >= m or min(qa) - max(pa) >= m:
                    return True
        return False

    bad = []
    for i in range(len(FP)):
        for j in range(i + 1, len(FP)):
            n1, p1, k1 = FP[i]
            n2, p2, k2 = FP[j]
            if k1 == k2 and k1 in ("keep", "flat") or {n1, n2} <= {"road", "plaza"}:
                continue
            if "part" in (k1, k2) and {n1, n2} & {"excavator", "excavator wheel", "discharge boom", "conveyor", "crusher",
                                                  "crusher stair", "gallery", "refinery", "pipe rack", "cold boxes",
                                                  "cold boxes ladder"} and (n1 == n2 or {n1, n2} in (
                    {"excavator", "excavator wheel"}, {"excavator", "discharge boom"}, {"discharge boom", "conveyor"},
                    {"conveyor", "crusher"}, {"crusher", "crusher stair"}, {"crusher", "gallery"}, {"gallery", "refinery"},
                    {"pipe rack", "cold boxes"}, {"pipe rack", "refinery"}, {"cold boxes", "cold boxes ladder"},
                    {"excavator wheel", "bank"})):
                continue
            if {n1, n2} & {"pit slab", "gantry yard"} and {n1, n2} & {"pipe rack", "dispatch tower", "gantry legs"}:
                continue                                    # (they stand on the slabs)
            if {n1, n2} in ({"excavator wheel", "bank"}, {"plaza", "monument"}, {"office", "office canopy"}, {"bank", "truck lane"}):
                continue
            if {n1, n2} & {"pit slab", "gantry yard", "stacker yard", "yard"} and any(n.startswith(("slot", "crates")) for n in (n1, n2)):
                continue                                    # (the slots and stacks on the slabs)
            pit_ = "pit lane" in (n1, n2)
            if "lane" in (k1, k2) and ("flat" in (k1, k2) or k1 == k2 and (n1 == n2 or not pit_) or "keep" in (k1, k2) and not pit_):
                continue                                    # (lanes cross each other, the slabs and the slots they serve; not the pit's)
            m = 1.0 if ("keep" in (k1, k2) or "flat" in (k1, k2)) else 2.0
            if not sep(p1, p2, m):
                c1 = (sum(p[0] for p in p1) / len(p1), sum(p[1] for p in p1) / len(p1))
                c2 = (sum(p[0] for p in p2) / len(p2), sum(p[1] for p in p2) / len(p2))
                bad.append(f"{n1} ({c1[0]:.0f}, {c1[1]:.0f}) and {n2} ({c2[0]:.0f}, {c2[1]:.0f}) closer than {m} m")
    for n, poly, k in FP:
        lim = HE_R + (7.5 if n == "office" else 0.5)       # (the office's far end on the flat beyond, as the pads)
        if k != "keep" and n not in ("road", "pad", "solar", "pit lane") and max(math.hypot(x, z) for x, z in poly) > lim:
            bad.append(f"{n} reaches past loc.r {HE_R:.0f} ({max(math.hypot(x, z) for x, z in poly):.1f})")
        if k not in ("keep", "flat"):
            for tx, tz in HE_TURRETS:
                if not sep(poly, rect(tx - 4, tz - 4, tx + 4, tz + 4), 6.0):
                    bad.append(f"{n} within 6 m of the turret at ({tx:.0f}, {tz:.0f})")
    for n, x, z, r, top in TALL:
        if top > HE_SPRITE - 8.0 and math.hypot(x, z) - r < 8.0:
            bad.append(f"{n} ({top:.0f} m) within 8 m of the name sign over the origin")
    for b_ in bad:
        print("CHECK", b_)
    print(f"CHECKED {label}: {len([f for f in FP if f[2] != 'keep'])} footprints: {len(bad)} problems")
    return len(bad)


# =====================================================================================================================
# THE LIVELY WORKS (draft 2, for B; the pit stop, draft 3): the land-trains' pit stop off the haul road, the stackers'
# yard west of it, the haul trucks' loop between the bank and the stockpile, the workshop, fuel depot, dispatch tower,
# gatehouse and weighbridge, the battery bank, the solar field
#
# The pit stop: the Prospectors bound for the Exchange leave the ring at the haul road's junction (traffic.js pitLane) and
# drive it one way: in along the haul road, left into the north bay (westbound) under the loading rack, whose arms come
# down over the tank cars; round the dispatch tower; east along the south bay under the gantry, which swaps each
# container for one from its row; right onto the haul road and out. The `pit` mark carries its centreline and stops.

PIT_N, PIT_S = 33.0, 51.0                              # the bays' lanes (z): the north one westbound, the south eastbound
PIT_UX = -14.0                                         # the U-turn round the dispatch tower between them (its middle x)
PIT_TURN = 14.0                                        # the turns off and onto the haul road (radius)
PIT_END = 116.0                                        # the pit's ends on the haul road's lanes (r): the junction's connectors take over
PIT_STOP = (-5.0, 33.0)                                # the tractors' middles at the north and south stops (x)
TRAILER_AT = (9.9, 19.8, 29.7)                         # a trailer's middle behind its tractor's (traffic.js populateRoad)
PIT_HALF = 2.7                                         # a land-train's half width over its tyres (traffic.js LANE)
LOAD_RACK = (0.0, 43.5, 27.0)                          # x0, x1, z: it ends where rack B starts; an arm over each trailer at the north stop
GANTRY_AT = (13.2, 54.5)                               # its middle: legs and rails at z +-15 (build_gantry.py), the trolley's run +-10
GANTRY_ROW = 59.0                                      # its row of containers (z), a slot by each trailer at the south stop
PIT_APRON = (-26.0, 41.0, 29.0, 56.0)                  # the pit's slab: x0, x1, z0, z1
GANTRY_SLAB = (-2.0, 28.5, 56.0, 71.5)                 # the gantry yard's slab, its south rail on it
YARD_AT = (-19.5, 80.0)                                # the container yard (in the haul road's frame), beyond the gantry
CRANE_AT = (-34.0, 84.0)                               # the tower crane, by the yard (in the haul road's frame)
TRUCK_LOOP = ((-78.0, -26.0, "F", 0, ""), (-65.0, -34.0, "F", 7, "load"), (-50.0, -30.0, "F", 0, ""),
              (-52.0, -19.0, "F", 7, "dump"), (-50.0, -2.0, "F", 0, ""), (-60.0, -6.0, "F", 0, ""), (-80.0, -14.0, "F", 0, ""))
PILE = (-63.0, -21.0, 6.5, 3.4)
WORKSHOP = (14.0, -28.0)
FUEL = (-4.0, 13.0)
BATTERY = (81.5, 0.0)
SOLAR = (-8.0, -104.0, 3, 8)
GATE_AT = (11.5, 104.0)
BARRIER_AT = (9.2, 98.0)                               # in the haul road's frame
SLOTS = {}                                            # slot id -> (site x, z, yaw, top y)


def pit_path(step=2.0):
    """the pit's centreline, one way round, a point every ~step m (see above)"""
    a = math.radians(HAUL)
    u, n = (math.cos(a), math.sin(a)), (math.sin(a), -math.cos(a))    # out along the haul road; across to its inbound lane
    lane = lambda t, s: (u[0] * t + n[0] * 3.8 * s, u[1] * t + n[1] * 3.8 * s)
    meet = lambda s, z: lane((z - n[1] * 3.8 * s) / u[1], s)          # where lane s (+1 in, -1 out) crosses the line z
    dense = []

    def line(p, q):
        k = max(1, int(math.hypot(q[0] - p[0], q[1] - p[1]) / 0.25))
        dense.extend((p[0] + (q[0] - p[0]) * i / k, p[1] + (q[1] - p[1]) * i / k) for i in range(k))

    def arc(c, r, a0, a1):
        k = max(2, int(abs(a1 - a0) * r / 0.25))
        dense.extend((c[0] + r * math.cos(a0 + (a1 - a0) * i / k), c[1] + r * math.sin(a0 + (a1 - a0) * i / k)) for i in range(k))

    def fillet(p, c, q, r):
        """p -> c -> q with c rounded off at radius r: the line to the arc, the arc; returns the arc's end"""
        d1 = ((c[0] - p[0]), (c[1] - p[1]))
        l1 = math.hypot(*d1)
        d1 = (d1[0] / l1, d1[1] / l1)
        d2 = ((q[0] - c[0]), (q[1] - c[1]))
        l2 = math.hypot(*d2)
        d2 = (d2[0] / l2, d2[1] / l2)
        phi = math.acos(max(-1.0, min(1.0, d1[0] * d2[0] + d1[1] * d2[1])))
        sg = 1.0 if d1[0] * d2[1] - d1[1] * d2[0] > 0 else -1.0
        t = r * math.tan(phi / 2)
        t1 = (c[0] - d1[0] * t, c[1] - d1[1] * t)
        ctr = (t1[0] - sg * d1[1] * r, t1[1] + sg * d1[0] * r)
        line(p, t1)
        a0 = math.atan2(t1[1] - ctr[1], t1[0] - ctr[0])
        arc(ctr, r, a0, a0 + sg * phi)
        return (c[0] + d2[0] * t, c[1] + d2[1] * t)

    e = fillet(lane(PIT_END, 1), meet(1, PIT_N), (PIT_UX, PIT_N), PIT_TURN)
    line(e, (PIT_UX, PIT_N))
    arc((PIT_UX, (PIT_N + PIT_S) / 2), (PIT_S - PIT_N) / 2, -PI / 2, -3 * PI / 2)
    e = fillet((PIT_UX, PIT_S), meet(-1, PIT_S), lane(PIT_END, -1), PIT_TURN)
    line(e, lane(PIT_END, -1))
    dense.append(lane(PIT_END, -1))
    out, run = [dense[0]], 0.0
    for p, q in zip(dense, dense[1:]):
        run += math.hypot(q[0] - p[0], q[1] - p[1])
        if run >= step:
            out.append(q)
            run = 0.0
    if out[-1] != dense[-1]:
        out[-1] = dense[-1]
    return out


def slot(sid, n, full, f, y0=0.12, yaw=None):
    """a slot of moved containers at the frame's origin: n containers the game stacks there, and on top the one the
    stackers or the gantry move (`full`: there at the start). Its mark carries where the moved box stands"""
    x, z = wpt(0, 0)
    yw = _yaw() if yaw is None else yaw
    SLOTS[sid] = (x, z, yw, y0 + n * 3.2)
    if BUILD[0]:
        mark("slot", y0, id=sid, n=n, full=int(full), f=f, yaw=round(yw, 4))
    foot("slot " + sid, rect(-1.75, -3.95, 1.75, 3.95), "keep")


def mover(model, pts, speed, phase):
    """a vehicle the game drives round a closed loop of (x, z, F|R, wait, act) points (F: drives forward into it, R: backs
    into it): its mark, and a lane footprint per leg"""
    if BUILD[0]:
        with at(0, 0):
            mark("mover", 0.0, model=model, speed=speed, phase=phase,
                 pts=";".join(f"{x:.2f},{z:.2f},{d},{w},{a}" for x, z, d, w, a in pts))
    P = list(pts) + [pts[0]]
    for (ax, az, *_), (bx2, bz2, *_) in zip(P, P[1:]):
        with at(ax, az, math.atan2(bx2 - ax, bz2 - az)):
            foot(model + " lane", rect(-2.5, 0.0, 2.5, math.hypot(bx2 - ax, bz2 - az)), "lane")


def pit():
    """the pit stop: its slab and lane lines, its mark, the loading rack, the dispatch tower in the U-turn, the gantry, its
    rails and its row"""
    x0, x1, z0, z1 = PIT_APRON
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    with at(cx, cz):
        siding(x1 - x0, z1 - z0, lines=[(PIT_UX + 1.0 - cx, x1 - 1.0 - cx, z - cz) for z in (PIT_N, PIT_S)])
        foot("pit slab", rect(-(x1 - x0) / 2, -(z1 - z0) / 2, (x1 - x0) / 2, (z1 - z0) / 2), "flat")
    pts = pit_path()
    stops = [(PIT_STOP[0], PIT_N), (PIT_STOP[1], PIT_S)]
    if BUILD[0]:
        with at(0, 0):
            mark("pit", 0.0, pts=";".join(f"{x:.2f},{z:.2f}" for x, z in pts), stops=";".join(f"{x:.2f},{z:.2f}" for x, z in stops),
                 trailers=",".join(str(t) for t in TRAILER_AT))
    for (ax, az), (bx2, bz2) in zip(pts, pts[1:]):
        with at(ax, az, math.atan2(bx2 - ax, bz2 - az)):
            foot("pit lane", rect(-PIT_HALF, 0.0, PIT_HALF, math.hypot(bx2 - ax, bz2 - az)), "lane")
    # the loading rack over the north bay: an arm over each trailer at the stop
    x0, x1, zr = LOAD_RACK
    with at((x0 + x1) / 2, zr):
        load_rack(x1 - x0, arms=[PIT_STOP[0] + t - (x0 + x1) / 2 for t in TRAILER_AT], reach=PIT_N - zr)
        foot("pipe rack", rect(-(x1 - x0) / 2, -1.3, (x1 - x0) / 2, 1.3), "part")
    with at(PIT_UX, (PIT_N + PIT_S) / 2):
        dispatch_tower()
        foot("dispatch tower", rect(-2.5, -2.5, 2.5, 2.5))        # (its cab overhangs the trains, 14 m up)
    # the gantry: its slab and rails, its mark (where the game builds it and the run it works), its row of slots
    gx0, gx1, gz0, gz1 = GANTRY_SLAB
    with at((gx0 + gx1) / 2, (gz0 + gz1) / 2):
        siding(gx1 - gx0, gz1 - gz0)
        foot("gantry yard", rect(-(gx1 - gx0) / 2, -(gz1 - gz0) / 2, (gx1 - gx0) / 2, (gz1 - gz0) / 2), "flat")
    gx, gz = GANTRY_AT
    run = (PIT_STOP[1] - TRAILER_AT[-1], PIT_STOP[1] - TRAILER_AT[0])
    with at(gx, gz):
        gantry_rails(run[0] - gx - 4.5, run[1] - gx + 4.5, 15.0)
        gm("gantry", x0=round(run[0], 2), x1=round(run[1], 2))
    for zr_ in (-15.0, 15.0):
        with at(gx, gz + zr_):
            foot("gantry legs", rect(run[0] - gx - 4.0, -1.0, run[1] - gx + 4.0, 1.0), "part")
    for i, t in enumerate(TRAILER_AT):
        with at(PIT_STOP[1] - t, GANTRY_ROW, PI / 2):
            slot(f"g{i}", 0, i != 1, FREIGHT_HE[i])
        with at(PIT_STOP[1] - t, GANTRY_ROW + 5.0, PI / 2):
            gm("crates", 0.12, n=1 + i % 2, f=",".join(FREIGHT_HE[(i + k + 1) % 4] for k in range(2)))
            foot("crates", rect(-1.75, -3.95, 1.75, 3.95), "keep")


def lively():
    pit()
    # the haul trucks' loop and the stockpile they tip onto
    px, pz, R, H = PILE
    with at(px, pz):
        ore_pile(R, H)
        foot("stockpile", circ(R, 16))
    haul_track([(x, z) for x, z, *_ in TRUCK_LOOP])
    mover("truck", TRUCK_LOOP, 4.0, 0.0)
    mover("truck", TRUCK_LOOP, 4.0, 0.5)
    # the buildings
    with at(*WORKSHOP):
        workshop(22.0)
        foot("workshop", rect(-11.5, -8.5, 13.3, 10.5))
    with at(*FUEL):
        fuel_depot()
        foot("fuel depot", rect(-9.0, -5.0, 9.0, 8.5))
    with at(BATTERY[0], BATTERY[1], PI / 2):
        battery_bank(3)
        foot("battery bank", rect(-5.3, -3.2, 5.3, 3.2))
    x, z, rows, cols = SOLAR
    with at(x, z):
        gm("solar", rows=rows, cols=cols)
        foot("solar", rect(-(cols * 6 + 4) / 2, -(rows * 5 + 2) / 2, (cols * 6 + 4) / 2, (rows * 5 + 2) / 2))
    with at(0, 0, outward(HAUL)):
        with at(GATE_AT[0], GATE_AT[1], -PI / 2):
            gatehouse()
            foot("gatehouse", rect(-2.2, -2.0, 2.2, 2.0))
        with at(-3.5, BARRIER_AT[1]):
            weighbridge()
        with at(BARRIER_AT[0], BARRIER_AT[1], PI):
            barrier_up()
            foot("barrier", rect(-0.4, -0.4, 0.4, 0.4))
    stackers()


STACK_SLAB = (-30.0, -2.0, 56.0, 77.0)                 # the stackers' yard: x0, x1, z0, z1
STACK_SLOTS = (("sa", -6.0, 59.0, PI / 2, 1, True), ("sb", -17.0, 59.0, PI / 2, 0, True), ("ya", -28.0, 66.0, 0.0, 1, False))
STACK_LOOP = ((-6.0, 64.5, "F", 6, "slot:sa"), (-6.0, 69.0, "R", 0, ""), (-10.0, 71.0, "F", 0, ""), (-14.0, 70.0, "F", 0, ""),
              (-17.0, 67.0, "F", 0, ""), (-17.0, 64.5, "F", 6, "slot:sb"), (-17.0, 68.5, "R", 0, ""),
              (-19.5, 66.5, "F", 0, ""), (-22.5, 66.0, "F", 6, "slot:ya"), (-18.5, 66.0, "R", 0, ""),
              (-15.0, 70.0, "R", 0, ""), (-12.0, 75.0, "R", 0, ""), (-8.0, 69.0, "F", 0, ""))


def stackers():
    """the stackers' yard west of the gantry: three slots (two picked from the south, one from the east) and a stack, and
    one loop both stackers drive half a round apart, so they never meet where it crosses itself"""
    x0, x1, z0, z1 = STACK_SLAB
    with at((x0 + x1) / 2, (z0 + z1) / 2):
        siding(x1 - x0, z1 - z0)
        foot("stacker yard", rect(-(x1 - x0) / 2, -(z1 - z0) / 2, (x1 - x0) / 2, (z1 - z0) / 2), "flat")
    for i, (sid, x, z, yaw, n, full) in enumerate(STACK_SLOTS):
        with at(x, z, yaw):
            slot(sid, n, full, ",".join(FREIGHT_HE[(i + k + 2) % 4] for k in range(n + 1)))
    with at(-24.0, 74.5, PI / 2):
        gm("crates", 0.12, n=2, f="kepler,meridian")
        foot("crates", rect(-1.75, -3.95, 1.75, 3.95), "keep")
    mover("stacker", STACK_LOOP, 3.2, 0.0)
    mover("stacker", STACK_LOOP, 3.2, 0.5)
