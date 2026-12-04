# The military base kit, two drafts (docs/military-proposals): the pieces Bastion Vostok-9, Vostok-4, Daedalus Citadel and
# the Daedalus Forward Post are built from (all code-built today: settlements.js dressBase, quonset, radar, searchlight; the
# walls and bastions world.js wallB and bastion). proposals/military_base.py stands a base up from them for the renders.
#
#   A, "Redoubt": dug in. A command bunker under a mound of regolith with a concrete portal and an armoured cupola; arched
#      barracks half-buried in berms; walls, piers, gun redoubts and the gate cast in sintered regolith, banked outside with
#      a glacis; a lattice searchlight tower; cast weapons pits, a bermed fuel revetment, an earth-covered magazine, a
#      banked arch motor bay.
#   B, "Blockhouse": stands up. A battered concrete command block with an overhanging glazed control cab; two-storey
#      barracks of armoured modules with a walkway and stair; walls of precast T-wall panels with a catwalk behind; cast
#      concrete gun towers tapering to the gun's seat (the ILMB's towers' top); a concrete searchlight tower; dragon's
#      teeth, a bunded tank farm, a T-walled container magazine, a steel motor shed.
#
# exec() it with REPO and COLL set; it execs kepler_kit.py for the frame (at), put(), the shapes and the collider helpers.
# three.js axes, metres. Each piece is built at the origin of the current frame, its front (door) toward +z; a wall run
# along x with its outside toward +z; a bastion's outside toward +x (as world.js bastion), its gun at its middle. `liv` is the slot that takes the
# faction's colour (one band per building), `liv + "_lit"` its glow. The drafts have no colliders or pivots; the radar and
# the searchlight, which turn in the game, are separate pieces.

import math, os

exec(open(os.path.join(REPO, "tools", "blender", "kepler_kit.py"), encoding="utf-8").read(), globals())

MIL_HEX = {
    "armour": 0x4A4660, "slate": 0x6B6F78, "cast": 0x9E97AE, "hazard": 0xFFD23F, "tire": 0x1D1A29, "plate": 0x7A7690,
    "vostok": 0xFF3B5C, "daedalus": 0xC77DFF,
    "vostok_lit": 0xFF3B5C, "daedalus_lit": 0xC77DFF, "amber": 0xFFD23F,
}
HEX.update(MIL_HEX)
GLOW_SLOTS.update({"vostok_lit": 3.0, "daedalus_lit": 3.0, "amber": 4.0})
SLOT_COLORS.update({k: S(v) for k, v in MIL_HEX.items()})


def oct_(r, a0=PI / 8):
    """an octagon's corners [(x, z)] at vertex radius r, a flat face toward +z (and +x, -z, -x)"""
    return ngon(r, 8, a0)


def cham(h, c=0.3):
    """a square of half side h with its corners cut by c * h, as [(x, z)]"""
    k = h * (1 - c)
    return [(h, -k), (h, k), (k, h), (-k, h), (-h, k), (-h, -k), (-k, -h), (k, -h)]


def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def half_tube(r_out, r_in, z0, z1, seg=18):
    """an arch's shell: a half tube standing on y 0, its axis along z from z0 to z1"""
    return xf(sector([(r_in, -z1), (r_out, -z1), (r_out, -z0), (r_in, -z0)], 0, PI, seg), (0, 0, 0), (-PI / 2, 0, 0))


def half_disc(r, z, t, seg=18):
    return xf(sector([(0.01, -t / 2), (r, -t / 2), (r, t / 2), (0.01, t / 2)], 0, PI, seg), (0, 0, z), (-PI / 2, 0, 0))


def band(bot, top, y0, y1, slot, t=0.015, ink=0.0):
    """paint round a prism or frustum: a thin plate on each face, from the outline bot [(x, z)] at y0 to top at y1, t thick
    outward (a hollow band, not a slab through what it wraps)"""
    n = len(bot)
    cx, cz = sum(p[0] for p in bot) / n, sum(p[1] for p in bot) / n
    for i in range(n):
        a0, a1, b0, b1 = bot[i], bot[(i + 1) % n], top[i], top[(i + 1) % n]
        ex, ez = a1[0] - a0[0], a1[1] - a0[1]
        ln = math.hypot(ex, ez)
        nx, nz = ez / ln, -ex / ln
        if nx * (a0[0] - cx) + nz * (a0[1] - cz) < 0:
            nx, nz = -nx, -nz
        inner = [(a0[0], y0, a0[1]), (a1[0], y0, a1[1]), (b1[0], y1, b1[1]), (b0[0], y1, b0[1])]
        outer = [(q[0] + nx * t, q[1], q[2] + nz * t) for q in inner]
        put(slot, ink, (inner + outer, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]))


def ring_band(r, y0, y1, seg, t=0.015):
    """paint round a cylinder(r, seg) (kit.cylinder's facets: its first corner at +z): a hollow ring on its facets"""
    return sector([(r, y0), (r + t, y0), (r + t, y1), (r, y1)], PI / 2, PI / 2 - TAU, seg)


def face_frame(phi):
    """the yaw that turns a piece's +z onto the ground direction phi (x = cos phi, z = sin phi)"""
    return PI / 2 - phi


def lamp_box(x, y, z, yaw=0.0, slot="lamp"):
    """a wall lamp: a dark housing on the face, the lit lens under it"""
    with at(x, z, yaw, y):
        put("dark", 0.02, bx(-0.35, -0.2, 0, 0.35, 0.2, 0.4))
        put(slot, 0.0, bx(-0.28, -0.26, 0.05, 0.28, -0.2, 0.36))


def stripes(x0, x1, y, z, h=0.4, n=7):
    """hazard chevrons over a door: alternating yellow and dark, 1 cm proud of the face at z"""
    w = (x1 - x0) / n
    for i in range(n):
        put("hazard" if i % 2 == 0 else "dark", 0.0, bx(x0 + i * w, y, z, x0 + (i + 1) * w, y + h, z + 0.02))


# ---------------------------------------------------------------------------------------------------------------------
# colliders and the game's marks (build_military.py: BUILD[0] set; no-ops in the drafts). In the current frame, scaled
# with it (a building built inside scaled(s) gets colliders s times the size).

def _sc():
    return _M[-1].to_3x3().col[0].length


def kbox(x0, y0, z0, x1, y1, z1):
    if BUILD[0]:
        s = _sc()
        _col(((x0 + x1) / 2, min(y0, y1), (z0 + z1) / 2), shape="box", hx=abs(x1 - x0) / 2 * s, hy=abs(y1 - y0) / 2 * s,
             hz=abs(z1 - z0) / 2 * s, yaw=_yaw())


def kslope(x0, x1, za, ya, zb, yb, thick=0.8):
    """a slab whose top runs from (za, ya) to (zb, yb), za < zb, x0 to x1 wide (kepler_kit cslope, scaled)"""
    if not BUILD[0]:
        return
    s = _sc()
    p = math.atan2(ya - yb, zb - za)
    cy, cz = (ya + yb) / 2 - thick / 2 * math.cos(p), (za + zb) / 2 - thick / 2 * math.sin(p)
    _col(((x0 + x1) / 2, cy - thick / 2, cz), shape="box", hx=abs(x1 - x0) / 2 * s, hy=thick / 2 * s,
         hz=math.hypot(zb - za, yb - ya) / 2 * s, yaw=_yaw(), pitch=p)


def kcyl(x, z, r, y0, y1):
    if BUILD[0]:
        s = _sc()
        _col((x, y0, z), shape="cyl", r=r * s, h=(y1 - y0) * s)


def khcyl(x, y, z, r, length):
    """a cylinder lying along the frame's z"""
    if BUILD[0]:
        s = _sc()
        _col((x, y, z), shape="hcyl", r=r * s, len=length * s, yaw=_yaw())


def kstack(r0, r1, y0, y1, n=3, x=0.0, z=0.0):
    """a steep round (or many-sided) taper from radius r0 at y0 to r1 at y1 as n cylinders, each as wide as its middle"""
    for i in range(n):
        ya, yb = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        kcyl(x, z, r0 + (r1 - r0) * (i + 0.5) / n, ya, yb)


def _face(a0, a1, b0, b1, y0, y1, out, thick):
    """one battered face of a frustum (bottom edge a0 a1 at y0, top edge b0 b1 at y1, `out` its outward normal) as slabs
    lying on it, in bands up the slope so a face narrowing upward isn't overshot at its top corners"""
    ex, ez = a1[0] - a0[0], a1[1] - a0[1]
    ln = math.hypot(ex, ez)
    ex, ez = ex / ln, ez / ln
    nb = max(1, math.ceil(abs(ln - math.hypot(b1[0] - b0[0], b1[1] - b0[1])) / 1.5))
    lerp = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    for k in range(nb):
        ta, tb, tm = k / nb, (k + 1) / nb, (k + 0.5) / nb
        pa0, pa1 = lerp(a0, b0, ta), lerp(a1, b1, ta)
        pb0, pb1 = lerp(a0, b0, tb), lerp(a1, b1, tb)
        pm0, pm1 = lerp(a0, b0, tm), lerp(a1, b1, tm)
        ma = ((pa0[0] + pa1[0]) / 2, (pa0[1] + pa1[1]) / 2)
        mb = ((pb0[0] + pb1[0]) / 2, (pb0[1] + pb1[1]) / 2)
        w = math.hypot(pm1[0] - pm0[0], pm1[1] - pm0[1])
        dz = (mb[0] - ma[0]) * out[0] + (mb[1] - ma[1]) * out[1]          # (negative: the face leans in)
        dx = (mb[0] - ma[0]) * ex + (mb[1] - ma[1]) * ez
        ya, yb = y0 + (y1 - y0) * ta, y0 + (y1 - y0) * tb
        # the frame: origin at the band's foot, +z out of the face, +x along the edge (yaw maps +x to (cos, -sin))
        yaw = math.atan2(out[0], out[1])
        with at(ma[0], ma[1], yaw):
            sx = 1 if (math.cos(yaw) * ex - math.sin(yaw) * ez) > 0 else -1
            xc = sx * dx / 2
            if dz < -0.02:
                kslope(xc - w / 2, xc + w / 2, dz, yb, 0.0, ya, thick)
            else:
                kbox(xc - w / 2, ya, -thick, xc + w / 2, yb, 0.0)


def kfrustum(bot, top, y0, y1, thick=0.8, cap=True):
    """colliders for frustum(bot, top, y0, y1): each face, and its top (a box over a four-sided top's bounds, else a
    cylinder at the top's inscribed radius)"""
    if not BUILD[0]:
        return
    n = len(bot)
    cx, cz = sum(p[0] for p in bot) / n, sum(p[1] for p in bot) / n
    for i in range(n):
        a0, a1 = bot[i], bot[(i + 1) % n]
        ex, ez = a1[0] - a0[0], a1[1] - a0[1]
        ln = math.hypot(ex, ez)
        if ln < 1e-6:
            continue
        nx, nz = ez / ln, -ex / ln
        if nx * (a0[0] - cx) + nz * (a0[1] - cz) < 0:
            nx, nz = -nx, -nz
        _face(a0, a1, top[i], top[(i + 1) % n], y0, y1, (nx, nz), thick)
    if cap:
        tc = min(thick, (y1 - y0))
        if n == 4:
            xs, zs = [p[0] for p in top], [p[1] for p in top]
            kbox(min(xs), y1 - tc, min(zs), max(xs), y1, max(zs))
        else:
            tx, tz = sum(p[0] for p in top) / n, sum(p[1] for p in top) / n
            ri = min(abs((q[0] - p[0]) * (tz - p[1]) - (q[1] - p[1]) * (tx - p[0])) / math.hypot(q[0] - p[0], q[1] - p[1])
                     for p, q in zip(top, top[1:] + top[:1]))
            kcyl(tx, tz, ri, y1 - tc, y1)


def kcross(h, y0, y1, c=0.3):
    """a cham(h, c) block from y0 to y1 as two crossed boxes (all of it but the corner triangles)"""
    k = h * (1 - c)
    kbox(-h, y0, -k, h, y1, k)
    kbox(-k, y0, -h, k, y1, h)


def kring(r0, r1, y0, y1, a0=0.0, a1=TAU, n=12, thick=0.8):
    """a conical ring (a glacis round a drum: radius r0 at y0 in to r1 at y1) from angle a0 to a1 (x = cos, z = sin)"""
    if not BUILD[0]:
        return
    for i in range(n):
        p, q = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        m = (p + q) / 2
        _face((math.cos(p) * r0, math.sin(p) * r0), (math.cos(q) * r0, math.sin(q) * r0),
              (math.cos(p) * r1, math.sin(p) * r1), (math.cos(q) * r1, math.sin(q) * r1), y0, y1, (math.cos(m), math.sin(m)), thick)


def karc(r0, r1, y0, y1, a0, a1, step=math.radians(15)):
    """a low curved wall between radii r0 and r1, a0 to a1 (x = cos, z = sin), as boxes"""
    n = max(1, math.ceil((a1 - a0) / step))
    da = (a1 - a0) / n
    for i in range(n):
        th = a0 + (i + 0.5) * da
        with at(0, 0, PI / 2 - th):
            kbox(-r1 * math.sin(da / 2) - 0.05, y0, r0, r1 * math.sin(da / 2) + 0.05, y1, r1)


def kprofile(pts, z0, z1, thick=0.5):
    """a shell along z from z0 to z1 whose cross-section is the polyline pts [(x, y)] (an arch), as slabs"""
    with at(0, 0, PI / 2):                                    # (this frame's +z is the outer x, its +x the outer -z)
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            if xa > xb:
                xa, ya, xb, yb = xb, yb, xa, ya
            kslope(-z1, -z0, xa, ya, xb, yb, thick)


_MARKS = [0]


def mark(role, y=0.0, **extras):
    """a pivot under ROOT at the current frame's origin (y up): a gun mount, a container stack, a kept-clear spot"""
    if BUILD[0]:
        _MARKS[0] += 1
        p = _M[-1] @ Vector((0, y, 0))
        return pivot(f"{PFX}{role}{_MARKS[0]}", tuple(p), ROOT, role=role, **extras)


@contextmanager
def turning(role):
    """build a part the game turns (the radar, the searchlight) under its own pivot at the current frame's origin, in that
    pivot's frame (the frame's scale kept, its turn dropped); in the drafts, in place"""
    if not BUILD[0]:
        yield
        return
    s = _sc()
    p = _M[-1] @ Vector((0, 0, 0))
    _MARKS[0] += 1
    piv = pivot(f"{PFX}{role}{_MARKS[0]}", tuple(p), ROOT, role=role)
    _M.append(Matrix.Scale(s, 4))
    try:
        with under(piv):
            yield
    finally:
        _M.pop()


# ---------------------------------------------------------------------------------------------------------------------
# shared by both drafts: the radar head and the searchlight (both turn in the game), a tank trap, the turret's stand-in

def radar(w, liv):
    """a search radar: pedestal, yoke, a curved lattice reflector w wide facing +z, a feed horn; its foot at y 0 (in the
    game a `radar` pivot it turns)"""
    with turning("radar"):
        _radar(w, liv)


def _radar(w, liv):
    put("dark", 0.03, cyl(0, 0.6, 0, 0.5, 1.2, 10, rt=0.38))
    R, yc = w * 0.62, 1.7
    put("light", 0.04, xf(sector([(R, -w / 2), (R + 0.06, -w / 2), (R + 0.06, w / 2), (R, w / 2)], -PI / 2 - 0.33, -PI / 2 + 0.33, 8), (0, yc, -w * 0.1 + R), (0, 0, PI / 2)))
    put(liv, 0.02, bx(-w / 2, yc - 0.08, -w * 0.1 - 0.2, w / 2, yc + 0.08, -w * 0.1 - 0.06))
    put("dark", 0.0, strut((0, 1.15, 0), (0, yc, -w * 0.1 - 0.12), 0.09, 5))
    put("dark", 0.0, strut((0, yc, -w * 0.1 - 0.03), (0, yc, w * 0.38), 0.05, 4))
    put("steel", 0.02, cyl(0, yc, w * 0.38, 0.14, 0.3, 8, rot=(PI / 2, 0, 0)))


def searchlight():
    """the searchlight: pedestal, fork, a drum housing tipped down 0.35 rad toward +z, its lens; foot at y 0 (the beam is the
    game's effect; in the game a `searchlight` pivot it turns)"""
    with turning("searchlight"):
        _searchlight()


def _searchlight():
    put("dark", 0.03, cyl(0, 0.4, 0, 0.35, 0.8, 8, rt=0.28))
    put("dark", 0.03, cyl(0, 0.85, 0, 0.75, 0.1, 12))                                    # the turntable
    for sx in (-1, 1):
        put("dark", 0.0, bx(sx * 0.53, 0.9, -0.1, sx * 0.63, 1.85, 0.1))
    put("light", 0.04, cyl(0, 1.7, 0, 0.48, 1.3, 12, rt=0.6, rot=(PI / 2 + 0.35, 0, 0)))
    put("lamp", 0.0, xf(cylinder(0.52, 0.52, 0.06, 12)[:2], (0, 1.7 - math.sin(0.35) * 0.66, math.cos(0.35) * 0.66), (PI / 2 + 0.35, 0, 0)))


def hedgehog(yaw=0.0):
    """a steel tank trap: three girders crossed, standing on their ends"""
    with at(0, 0, yaw):
        for rx, rz in ((0.62, 0), (-0.31, 0.54), (-0.31, -0.54)):
            put("steel", 0.03, box(0, 0.95, 0, 0.3, 2.5, 0.3, (rx, 0, rz)))
        kcyl(0, 0, 0.9, 0, 1.8)


TURRET = []                                      # the game's turret's parts, once built: (slot, ink, verts, faces)
TURRET_SLOT = {"panel": "armour", "red": "redlamp"}


def containers(n):
    """a stack of n standard cargo containers (the land-train's box, CARGO_BOX in src/models.js: 3.5 by 7.9, 3.2 tall), long
    along z: in the game a `crates` mark the game stacks them at (src/settlements.js cargoStack), in the drafts a plain stand-in"""
    if BUILD[0]:
        mark("crates", n=n, yaw=_yaw())
        return
    for j in range(n):
        put("slate", 0.04, bx(-1.75, j * 3.2, -3.95, 1.75, j * 3.2 + 3.1, 3.95))


def turret(liv):
    """the game's defence turret, Bastion (tools/blender/build_turret.py, built here once without exporting), in the
    faction's colours as the game paints it (its body the faction's colour, its lenses lit in it); its foot on y 0, its
    guns toward +z. The game's size (only the ILMB's are scaled up, 1.35)."""
    if not TURRET:
        src = os.path.join(REPO, "tools", "blender", "build_turret.py")
        was = os.environ.get("MOONRUNNER_EXPORT")
        os.environ["MOONRUNNER_EXPORT"] = "0"
        g = {"__file__": src, "__name__": "__turret__"}
        exec(open(src, encoding="utf-8").read(), g)
        if was is None:
            del os.environ["MOONRUNNER_EXPORT"]
        else:
            os.environ["MOONRUNNER_EXPORT"] = was
        bpy.context.view_layer.update()
        c = bpy.data.collections[g["COLL"]]
        for o in list(c.objects):
            if o.type == "MESH":
                w = o.matrix_world
                vs = [w @ v.co for v in o.data.vertices]
                TURRET.append((o.active_material.name.split(".")[0], o.get("ink", 0.0), [(v.x, v.z, -v.y) for v in vs],
                               [tuple(p.vertices) for p in o.data.polygons]))
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
    for slot, ink, vs, fs in TURRET:
        slot = liv if slot == "body" else liv + "_lit" if slot == "lens" else TURRET_SLOT.get(slot, slot)
        put(slot, ink, (vs, fs))


# =====================================================================================================================
# DRAFT A, "Redoubt"

def bunker_a(R, H, liv):
    """The command bunker under a mound: an octagonal bank of regolith (R * 1.12 at the foot) over a concrete roof slab; a
    concrete portal block driven into its front with the blast door; an armoured octagonal cupola with vision slits on the
    slab, the radar on its cap; antenna masts and vents. R 21 / H 12.5 (a base), 13 / 9 (a post)."""
    hm = H * 0.7
    rv = lambda y: R * 1.12 - R * 0.46 * (y / hm)
    ap = lambda y: rv(y) * math.cos(PI / 8)
    put("regolith", 0.12, frustum(oct_(rv(0)), oct_(rv(hm)), 0, hm))
    kfrustum(oct_(rv(0)), oct_(rv(hm)), 0, hm, thick=1.5, cap=False)
    put("concrete", 0.06, frustum(oct_(rv(hm) + 0.4), oct_(rv(hm) + 0.2), hm - 0.1, hm + 0.5))
    kfrustum(oct_(rv(hm) + 0.4), oct_(rv(hm) + 0.2), hm - 0.1, hm + 0.5)
    yr = hm + 0.5
    # the portal: its top comes out of the bank's slope, its face 0.6 m proud of the foot
    wp, hp = R * 0.55, hm * 0.72
    zb, zf = ap(hp) - 2.5, ap(0) + 0.6
    put("concrete", 0.1, bx(-wp / 2, 0, zb, wp / 2, hp, zf))
    put("concrete", 0.05, bx(-wp / 2 - 0.3, hp, zb, wp / 2 + 0.3, hp + 0.5, zf + 0.4))       # its coping
    kbox(-wp / 2, 0, zb, wp / 2, hp, zf)
    kbox(-wp / 2 - 0.3, hp, zb, wp / 2 + 0.3, hp + 0.5, zf + 0.4)
    put(liv, 0.0, bx(-wp / 2, hp - 0.6, zf - 0.005, wp / 2, hp - 0.1, zf + 0.015))          # the faction band
    dw, dh = min(5.2, wp * 0.5), min(4.2, hp * 0.62)
    put("armour", 0.05, bx(-dw / 2 - 0.6, 0, zf - 0.6, dw / 2 + 0.6, dh + 0.6, zf + 0.15))  # the door's frame, set in
    kbox(-dw / 2 - 0.6, 0, zf - 0.6, dw / 2 + 0.6, dh + 0.6, zf + 0.15)
    put("tire", 0.0, bx(-dw / 2, 0.05, zf - 0.6, dw / 2, dh, zf - 0.38))                    # the blast door, recessed
    put("dark", 0.0, bx(-0.04, 0.05, zf - 0.38, 0.04, dh, zf - 0.36))
    stripes(-dw / 2, dw / 2, dh + 0.05, zf + 0.15, 0.4)
    for sx in (-1, 1):
        lamp_box(sx * (dw / 2 + 1.3), dh - 0.2, zf, 0)
    put("concrete", 0.03, bx(-wp / 2 - 2, 0, zf, wp / 2 + 2, 0.3, zf + 8))                  # the apron
    # the cupola: an armoured drum on the slab, a slit in each face, a cap; the radar turns on the cap
    rc = R * 0.26
    lean = rc * 0.08
    put("armour", 0.08, frustum(oct_(rc), oct_(rc - lean), yr, yr + 2.6))
    for j in range(8):
        phi = j * PI / 4
        ys = yr + 1.7
        a = (rc - lean * 1.7 / 2.6) * math.cos(PI / 8)
        with at(math.cos(phi) * a, math.sin(phi) * a, face_frame(phi)):
            put("tire", 0.0, box(0, ys, 0.0, rc * 0.5, 0.4, 0.06, (-math.atan(lean / 2.6), 0, 0)))
            put("pane", 0.0, box(0, ys - 0.1, 0.03, rc * 0.42, 0.14, 0.04, (-math.atan(lean / 2.6), 0, 0)))
    put("roof", 0.05, frustum(oct_(rc + 0.2), oct_(rc * 0.75), yr + 2.6, yr + 3.2))
    kcyl(0, 0, (rc - lean / 2) * 0.96, yr, yr + 2.6)
    kcyl(0, 0, (rc + 0.2 + rc * 0.75) / 2 * 0.95, yr + 2.6, yr + 3.2)
    # masts at the slab's back corners, two mushroom vents
    for sx in (-1, 1):
        x, z = sx * rv(hm) * 0.55, -rv(hm) * 0.55
        put("dark", 0.02, cyl(x, yr + 3.5, z, 0.07, 7, 5, rt=0.04))
        put("redlamp", 0.0, ball(x, yr + 7.1, z, 0.22, 8, 6))
        vx, vz = sx * rv(hm) * 0.6, rv(hm) * 0.35
        put("steel", 0.03, cyl(vx, yr + 0.7, vz, 0.35, 1.4, 8))
        put("steel", 0.03, cyl(vx, yr + 1.5, vz, 0.7, 0.3, 8, rt=0.45))
        kcyl(vx, vz, 0.6, yr, yr + 1.65)
    return yr + 3.2                                                  # the radar's foot


def barracks_a(r, L, liv):
    """Arched barracks half-buried: a ribbed half tube (r, L) on a footing, banked with regolith to 0.6 r up its sides and
    over its back; a steel end wall and an airlock vestibule at the front, its door framed in the faction's colour; a vent.
    r 8 / L 30 (a base), 5.5 / 18 (a post). The footing is FT tall: a step even at 1.2 times the size."""
    FT = 0.34
    put("concrete", 0.04, bx(-r - 0.5, 0, -L / 2 - 0.5, r + 0.5, FT, L / 2 + 0.5))
    with at(0, 0, 0, FT):
        put("panel", 0.1, half_tube(r, r - 0.25, -L / 2, L / 2, 20))
        z = -L / 2 + 1.5
        while z < L / 2 - 0.5:
            put("steel", 0.015, xf(sector([(r - 0.02, -0.12), (r + 0.1, -0.12), (r + 0.1, 0.12), (r - 0.02, 0.12)], 0, PI, 20), (0, 0, z), (-PI / 2, 0, 0)))
            z += 3.0
        put("metal", 0.06, half_disc(r - 0.05, L / 2 - 0.1, 0.2, 20))
        put("metal", 0.06, half_disc(r - 0.05, -L / 2 + 0.1, 0.2, 20))
    khcyl(0, FT, 0, r, L)
    # the bank: up the sides to 0.6 r, over the back, sloping down in front of the front few metres
    yb = FT + 0.6 * r
    put("regolith", 0.1, frustum(rect(-r - 3.4, -L / 2 - 3.4, r + 3.4, L / 2 - 1.0), rect(-0.84 * r, -L / 2 - 0.5, 0.84 * r, L / 2 - 1.0 - 0.55 * r), 0, yb))
    kfrustum(rect(-r - 3.4, -L / 2 - 3.4, r + 3.4, L / 2 - 1.0), rect(-0.84 * r, -L / 2 - 0.5, 0.84 * r, L / 2 - 1.0 - 0.55 * r), 0, yb, thick=1.2, cap=False)   # (its top is under the arch)
    # the vestibule
    w, h, zo = 3.6, 3.4, L / 2 + 2.8
    put("slate", 0.06, bx(-w / 2, FT, L / 2 - 0.2, w / 2, FT + h, zo))
    put("roof", 0.04, bx(-w / 2 - 0.2, FT + h, L / 2 - 0.2, w / 2 + 0.2, FT + 0.3 + h, zo + 0.6))
    kbox(-w / 2, FT, L / 2 - 0.2, w / 2, FT + h, zo)
    kbox(-w / 2 - 0.2, FT + h, L / 2 - 0.2, w / 2 + 0.2, FT + 0.3 + h, zo + 0.6)
    put(liv, 0.03, bx(-1.35, FT, zo, 1.35, FT + 2.85, zo + 0.12))
    put("tire", 0.0, bx(-1.05, FT + 0.05, zo + 0.12, 1.05, FT + 2.55, zo + 0.16))
    put("lamp", 0.0, bx(-0.9, 0.62 + h, zo + 0.25, 0.9, 0.7 + h, zo + 0.5))
    put("concrete", 0.03, bx(-w / 2 - 0.4, 0, zo - 0.3, w / 2 + 0.4, FT, zo + 2.2))
    for sx in (-1, 1):
        put("window", 0.0, bx(sx * r * 0.42 - 0.5, FT + r * 0.5, L / 2 + 0.005, sx * r * 0.42 + 0.5, FT + r * 0.5 + 0.35, L / 2 + 0.02))
    put("steel", 0.03, cyl(0, FT + r + 0.5, -L / 2 + 3, 0.3, 1.6, 8))
    put("steel", 0.03, cyl(0, FT + r + 1.35, -L / 2 + 3, 0.6, 0.25, 8, rt=0.4))
    kcyl(0, -L / 2 + 3, 0.5, FT + r - 0.3, FT + r + 1.47)


def wall_a(x0, x1, liv, lamps=True):
    """A run of cast wall from x0 to x1 along x, its outside toward +z: sintered regolith cast in bays of about 8 m (a joint
    between them), battered both faces (4 m through at the foot, 2.6 m at the top, 6 m up); a concrete walk on top and a
    parapet along its outer edge with an embrasure every 4 m (7.4 m to its top); a regolith glacis banked against the
    outside to 2.2 m; the faction band on the parapet's inner face; red lamps outside; steps up the inner face every 24 m."""
    n = max(1, round((x1 - x0) / 8))
    w = (x1 - x0) / n
    for i in range(n):
        a, b = x0 + i * w + 0.02, x0 + (i + 1) * w - 0.02
        put("cast", 0.08, frustum(rect(a, -2.0, b, 2.0), rect(a, -1.3, b, 1.3), 0, 6.0))
    kfrustum(rect(x0, -2.0, x1, 2.0), rect(x0, -1.3, x1, 1.3), 0, 6.0, thick=1.0, cap=False)
    put("concrete", 0.05, bx(x0, 6.0, -1.45, x1, 6.25, 1.45))                              # the walk's coping
    kbox(x0, 6.0, -1.45, x1, 6.25, 1.45)
    kbox(x0, 6.25, 0.7, x1, 6.85, 1.3)
    m = max(1, round((x1 - x0) / 4))
    for i in range(m):                                                                     # the parapet, an embrasure between each
        a, b = x0 + (x1 - x0) * i / m, x0 + (x1 - x0) * (i + 1) / m
        put("cast", 0.05, bx(a, 6.25, 0.7, b, 6.85, 1.3))
        put("cast", 0.05, bx(a + 0.45 if i else a, 6.85, 0.7, b - 0.45 if i < m - 1 else b, 7.4, 1.3))
        kbox(a + 0.45 if i else a, 6.85, 0.7, b - 0.45 if i < m - 1 else b, 7.4, 1.3)
    put(liv, 0.0, bx(x0, 6.35, 0.685, x1, 6.7, 0.7))
    yg = 2.2
    zf = 2.0 - 0.7 * yg / 6.0                                                              # the outer face at the glacis' top
    put("regolith", 0.06, frustum(rect(x0, zf - 0.25, x1, 5.8), rect(x0, zf - 0.25, x1, zf + 0.05), 0, yg))
    kfrustum(rect(x0, zf - 0.25, x1, 5.8), rect(x0, zf - 0.25, x1, zf + 0.05), 0, yg, cap=False)
    for x in ([] if not lamps else [x0 + 7 + 14 * i for i in range(int((x1 - x0 - 4) // 14))]):
        lamp_box(x, 4.2, 2.0 - 0.7 * 4.2 / 6.0, 0, "redlamp")
    n = int((x1 - x0) // 24)
    for i in range(n):                                                                     # steel steps up the inner face
        xc = x0 + (x1 - x0) * (i + 0.5) / max(1, n)
        for s in range(15):
            y1 = (s + 1) * 0.4
            z1 = -2.0 + 0.7 * min(6.0, y1) / 6.0
            put("steel", 0.02, bx(xc - 0.6, y1 - 0.08, z1 - (15 - s) * 0.28, xc + 0.6, y1, z1 - (14 - s) * 0.28))
        put("steel", 0.0, strut((xc - 0.65, 0, -2.0 - 15 * 0.28), (xc - 0.65, 6.0, -1.3), 0.06, 4))
        put("steel", 0.0, strut((xc + 0.65, 0, -2.0 - 15 * 0.28), (xc + 0.65, 6.0, -1.3), 0.06, 4))
        kslope(xc - 0.6, xc + 0.6, -2.0 - 15 * 0.28, 0.0, -1.3, 6.0, 0.4)


def pier_a():
    """where two runs of cast wall meet at an angle: a battered octagonal pier over the joint, its own glacis on the outside
    (its frame's +z)"""
    put("cast", 0.08, frustum(oct_(2.7), oct_(2.1), 0, 7.4))
    put("concrete", 0.05, frustum(oct_(2.25), oct_(2.25), 7.4, 7.7))
    put("regolith", 0.06, sector([(2.4, 0), (6.0, 0), (2.4, 2.2)], 0, PI, 12))
    kstack(2.55, 2.0, 0, 7.4, 2)
    kcyl(0, 0, 2.15, 7.4, 7.7)
    kring(6.0, 2.4, 0, 2.2, 0, PI, 6)


SEAT, COLLAR = 2.8, 0.25        # the turret's seat atop a gun tower: a collar just wider than its foot (2.5), as the ILMB's
TAPER = 0.6                     # the tower top's rise per metre in toward the seat


def seat(sides, r_top, y_top, top, liv, ink=0.1, slot="armour"):
    """a gun tower's top, as the ILMB's: from a crisp edge at the drum's top (vertex radius r_top at y_top) a straight taper
    in to the seat, its dark collar on top up to `top`, where the turret stands, a lit band round the collar in the
    faction's colour"""
    a0 = PI / 2 if sides > 8 else PI / 8
    y1 = top - COLLAR
    put(slot, ink, frustum(ngon(r_top, sides, a0), ngon(SEAT, sides, a0), y_top, y1))
    put("dark", 0.05, frustum(ngon(SEAT, sides, a0), ngon(SEAT, sides, a0), y1, top))
    band(ngon(SEAT, sides, a0), ngon(SEAT, sides, a0), y1 + 0.05, top - 0.04, liv + "_lit")
    kstack(r_top * 0.97, SEAT, y_top, y1, 3)
    kcyl(0, 0, SEAT, y1, top)
    mark("mount", top, wall=1)                                   # (the game stands its turret here)


def bastion_a(r, liv, top=11.1):
    """A gun redoubt of cast regolith: a drum battered from r + 0.3 to r - 0.3, banked round with a glacis to 2.4 m; lit
    slits; the faction band under its crisp top edge; a concrete taper in from it to the turret's seat at the middle (top),
    as the ILMB's towers."""
    rd = r - 0.3
    yd = top - COLLAR - TAPER * (rd - SEAT)
    rv = lambda y: r + 0.3 - 0.6 * y / yd
    put("regolith", 0.06, sector([(r + 0.2, 0), (r + 3.8, 0), (r, 2.4)], 0, TAU, 24))
    put("cast", 0.12, frustum(ngon(r + 0.3, 24, PI / 2), ngon(rd, 24, PI / 2), 0, yd))
    kring(r + 3.8, r, 0, 2.4, n=16)
    kstack(r + 0.3, rd, 0, yd, 3)
    tilt = -math.atan(0.6 / yd)
    for j in range(6):
        a = TAU * (j + 0.5) / 6
        rr = rv(5.6) * math.cos(PI / 24)
        with at(math.cos(a) * (rr + 0.02), math.sin(a) * (rr + 0.02), face_frame(a)):
            put("tire", 0.0, box(0, 5.6, 0, 0.5, 1.3, 0.06, (tilt, 0, 0)))
            put("pane", 0.0, box(0, 5.6, 0.03, 0.3, 1.0, 0.04, (tilt, 0, 0)))
    band(ngon(rv(yd - 0.7), 24, PI / 2), ngon(rv(yd - 0.3), 24, PI / 2), yd - 0.7, yd - 0.3, liv)
    seat(24, rd, yd, top, liv, slot="concrete")


def gate_a(half, gw, liv):
    """The gate, filling the wall's gap from -half to half along x (outside +z): two cast towers (7 m square at the foot, 9
    tall, battered) either side of a gw opening, a steel gantry over the way with the faction's band and two lamps, a boom
    barrier and a guard hut inside; cast wall runs out to the gap's ends."""
    for sx in (-1, 1):
        xc = sx * (gw / 2 + 3.5)
        with at(xc, 0):
            put("cast", 0.12, frustum(rect(-3.5, -3.5, 3.5, 3.5), rect(-3.0, -3.0, 3.0, 3.0), 0, 9.0))
            put("concrete", 0.06, bx(-3.2, 9.0, -3.2, 3.2, 9.4, 3.2))
            put("tire", 0.0, bx(-0.7, 6.4, 3.06, 0.7, 7.4, 3.1))
            put("pane", 0.0, bx(-0.55, 6.5, 3.1, 0.55, 7.3, 3.12))
            lamp_box(-sx * 2.0, 7.9, 3.0, 0, "lamp")
        wall_a(min(sx * (gw / 2 + 7), sx * half), max(sx * (gw / 2 + 7), sx * half), liv, lamps=False)
    put("steel", 0.05, bx(-gw / 2 - 0.4, 7.6, -0.6, gw / 2 + 0.4, 8.6, 0.6))
    put(liv, 0.0, bx(-gw / 2 + 0.5, 7.95, 0.6, gw / 2 - 0.5, 8.25, 0.612))
    for sx in (-1, 1):
        put("lamp", 0.0, bx(sx * gw / 4 - 0.8, 7.5, -0.3, sx * gw / 4 + 0.8, 7.6, 0.3))
    with at(gw / 2 - 1.2, -5):
        put("concrete", 0.03, bx(-0.6, 0, -0.6, 0.6, 1.2, 0.6))
        for i in range(8):
            put("light" if i % 2 else liv, 0.0, bx(-0.6 - i * 0.75, 1.0, -0.1, -0.6 - (i + 1) * 0.75, 1.2, 0.1))
    with at(gw / 2 + 2.5, -8.5):
        put("slate", 0.05, bx(-1.6, 0, -1.6, 1.6, 2.7, 1.6))
        put("roof", 0.04, bx(-1.9, 2.7, -1.9, 1.9, 3.0, 1.9))
        put("window", 0.0, bx(-1.605, 1.3, -1.2, -1.6, 2.1, 1.2))
        put("window", 0.0, bx(-1.2, 1.3, 1.6, 1.2, 2.1, 1.605))


def nest_a(r, a0, a1):
    """a weapons pit's cast parapet: an arc at radius r from angle a0 to a1 (x = cos, z = sin), 1.3 m tall, battered, banked
    outside"""
    n = max(4, round((a1 - a0) * r / 0.8))
    put("cast", 0.05, sector([(r - 0.5, 0), (r + 0.5, 0), (r + 0.3, 1.3), (r - 0.3, 1.3)], a0, a1, n))
    put("regolith", 0.05, sector([(r + 0.45, 0), (r + 2.2, 0), (r + 0.33, 1.0)], a0, a1, n))
    karc(r - 0.45, r + 0.45, 0, 1.3, a0, a1)
    kring(r + 2.2, r + 0.45, 0, 1.0, a0, a1, max(3, round((a1 - a0) / 0.35)))



def fuel_a(liv):
    """two horizontal tanks on saddles in a U of regolith bank open to +z, a pump box and its line"""
    for sx in (-1, 1):
        x = sx * 2.4
        put("light", 0.06, cyl(x, 2.2, 0, 1.6, 8, 14, rot=(PI / 2, 0, 0)))
        for sz in (-1, 1):
            put("light", 0.04, ball(x, 2.2, sz * 4, 1.6, 14, 8, (1, 1, 0.3)))
            put("concrete", 0.03, bx(x - 1.2, 0, sz * 2.6 - 0.4, x + 1.2, 1.0, sz * 2.6 + 0.4))
        put(liv, 0.0, xf(ring_band(1.6, -0.3, 0.3, 14), (x, 2.2, 0), (PI / 2, 0, 0)))
        khcyl(x, 2.2, 0, 1.6, 8.9)
    put("regolith", 0.08, frustum(rect(-7.5, -8.5, 7.5, -5.0), rect(-6.0, -7.0, 6.0, -5.6), 0, 3.2))
    kfrustum(rect(-7.5, -8.5, 7.5, -5.0), rect(-6.0, -7.0, 6.0, -5.6), 0, 3.2)
    for sx in (-1, 1):
        bot, top = rect(sx * 5.4 if sx > 0 else -8.8, -5.0, 8.8 if sx > 0 else -5.4, 5.6), rect(sx * 5.6 if sx > 0 else -7.0, -5.6, 7.0 if sx > 0 else -5.6, 4.0)
        put("regolith", 0.08, frustum(bot, top, 0, 3.2))
        kfrustum(bot, top, 0, 3.2)
    put("slate", 0.04, bx(-1.0, 0, 5.2, 1.0, 1.6, 6.4))
    kbox(-1.0, 0, 5.2, 1.0, 1.6, 6.4)
    for sx in (-1, 1):
        put("steel", 0.0, path_tube([(sx * 2.4, 0.9, 4.0), (sx * 2.4, 0.5, 4.6), (sx * 0.6, 0.5, 5.2)], 0.12, 6))


def magazine_a(liv, n=4):
    """an earth-covered magazine: a small arch (r 3, 8 long) banked over, a steel door, hazard band; the ammo in standard
    cargo containers in front, two stacks of two either side of the door"""
    with at(0, 0, 0, 0.3):
        put("panel", 0.06, half_tube(3.0, 2.8, -4, 4, 14))
        put("metal", 0.05, half_disc(2.95, 3.95, 0.2, 14))
    khcyl(0, 0.3, 0, 3.0, 8.0)
    put("concrete", 0.03, bx(-3.4, 0, -4.4, 3.4, 0.3, 4.4))
    put("regolith", 0.08, frustum(rect(-6.2, -7.0, 6.2, 3.6), rect(-1.4, -4.6, 1.4, 1.4), 0, 3.6))
    kfrustum(rect(-6.2, -7.0, 6.2, 3.6), rect(-1.4, -4.6, 1.4, 1.4), 0, 3.6, thick=1.0)
    put("tire", 0.0, bx(-1.2, 0.3, 4.05, 1.2, 2.6, 4.1))
    stripes(-1.2, 1.2, 2.65, 4.05, 0.3, 5)
    put(liv, 0.03, bx(-1.6, 0.3, 4.05, -1.25, 2.6, 4.15))
    put(liv, 0.03, bx(1.25, 0.3, 4.05, 1.6, 2.6, 4.15))
    for sx in (-1, 1):                                       # two stacks of two either side of the door, clear of it
        with at(sx * 4.2, 8.55):
            containers(2)


def tower_a(th, liv):
    """The searchlight tower: a square steel lattice (4.2 m at the foot, 2.2 at the top) on concrete piers, braced in X
    each bay; a deck with a rail, a cabin with a lit window band and the faction's colour on its roof edge; a ladder up
    the -z face through a hatch. The searchlight stands on the cabin roof at th + 3.0."""
    w0, w1 = 2.1, 1.1
    n = max(4, round(th / 5))
    leg = lambda sx, sz, y: (sx * (w0 + (w1 - w0) * y / th), y, sz * (w0 + (w1 - w0) * y / th))
    for sx in (-1, 1):
        for sz in (-1, 1):
            put("concrete", 0.03, bx(sx * w0 - 0.6, 0, sz * w0 - 0.6, sx * w0 + 0.6, 0.6, sz * w0 + 0.6))
            put("steel", 0.03, strut(leg(sx, sz, 0.6), leg(sx, sz, th), 0.18, 4))
    for i in range(n):
        y0, y1 = 0.6 + (th - 0.6) * i / n, 0.6 + (th - 0.6) * (i + 1) / n
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            put("panel", 0.0, strut(leg(*a, y1), leg(*b, y1), 0.1, 4))
            put("panel", 0.0, strut(leg(*a, y0), leg(*b, y1), 0.07, 4))
            put("panel", 0.0, strut(leg(*b, y0), leg(*a, y1), 0.07, 4))
    put("dark", 0.05, bx(-2.6, th, -2.6, 2.6, th + 0.35, 2.6))
    for i in range(4):                                       # the lattice as a column tapering with its legs
        ya, yb = 0.6 + (th - 0.6) * i / 4, 0.6 + (th - 0.6) * (i + 1) / 4
        hw = w0 + (w1 - w0) * ((ya + yb) / 2) / th + 0.15
        kbox(-hw, ya, -hw, hw, yb, hw)
    kbox(-2.6, th, -2.6, 2.6, th + 0.35, 2.6)
    kbox(-1.8, th + 0.35, -1.6, 1.8, th + 2.75, 1.8)
    kbox(-2.1, th + 2.75, -1.9, 2.1, th + 3.0, 2.1)
    rail("steel", [(-2.5, th + 0.35, -2.5), (2.5, th + 0.35, -2.5), (2.5, th + 0.35, 2.5), (-2.5, th + 0.35, 2.5), (-2.5, th + 0.35, -1.2)], every=1.7)
    put("panel", 0.06, bx(-1.8, th + 0.35, -1.6, 1.8, th + 2.75, 1.8))
    band(rect(-1.8, -1.6, 1.8, 1.8), rect(-1.8, -1.6, 1.8, 1.8), th + 1.45, th + 2.15, "window", 0.006)
    put("roof", 0.04, bx(-2.1, th + 2.75, -1.9, 2.1, th + 3.0, 2.1))
    band(rect(-2.1, -1.9, 2.1, 2.1), rect(-2.1, -1.9, 2.1, 2.1), th + 2.78, th + 2.97, liv)
    put("tire", 0.0, bx(-0.5, th + 0.36, 1.8, 0.5, th + 2.2, 1.82))
    for sx in (-0.25, 0.25):
        put("steel", 0.0, strut((sx, 0.6, -w0 - 0.45), (sx, th + 1.45, -w1 - 0.45), 0.035, 4))
    for i in range(int((th - 0.6) / 0.35)):
        y = 0.9 + i * 0.35
        z = -(w0 + (w1 - w0) * (y - 0.6) / (th + 0.85)) - 0.45
        put("steel", 0.0, strut((-0.25, y, z), (0.25, y, z), 0.022, 4))
    return th + 3.0


# =====================================================================================================================
# DRAFT B, "Blockhouse"

def bunker_b(R, H, liv):
    """The command block: a battered concrete block on a chamfered square (0.86 R at the foot, 0.72 R at the roof), the
    faction band under its roof slab, slits in each face; a glazed control cab overhanging its base (an octagon widening
    upward, raked glass, mullions) on the slab, the radar on the cab's roof; a porch of two fins and a canopy over the
    blast door; masts. R 21 / H 12.5 (a base), 13 / 9 (a post)."""
    hb = H * 0.75
    s = lambda y: R * 0.86 - R * 0.14 * (y - 0.8) / (hb - 0.8)
    k = (R * 0.14) / (hb - 0.8)
    put("concrete", 0.06, frustum(cham(R * 0.95), cham(R * 0.95), 0, 0.8))
    kfrustum(cham(R * 0.95), cham(R * 0.95), 0, 0.8, cap=False)            # (a ledge a step too tall to walk up: it collides)
    kcross(R * 0.95, 0, 0.8)
    put("armour", 0.08, frustum(cham(s(0.8)), cham(s(hb)), 0.8, hb))
    kfrustum(cham(s(0)), cham(s(hb)), 0, hb, thick=1.5, cap=False)
    y1, y2 = hb - 1.1, hb - 0.4
    band(cham(s(y1)), cham(s(y2)), y1, y2, liv)
    put("concrete", 0.07, frustum(cham(s(hb) + 0.5), cham(s(hb) + 0.5), hb, hb + 0.6))
    kfrustum(cham(s(hb) + 0.5), cham(s(hb) + 0.5), hb, hb + 0.6, cap=False)
    kcross(s(hb) + 0.5, hb, hb + 0.6)
    # slits, three to a face on the sides and back
    for phi in (0, PI, -PI / 2):
        for i in (-1, 0, 1):
            ys = hb * 0.6
            with at(math.cos(phi) * (s(ys) + 0.03), math.sin(phi) * (s(ys) + 0.03), face_frame(phi)):
                put("tire", 0.0, box(i * R * 0.38, ys, 0, R * 0.22, 0.5, 0.06, (-math.atan(k), 0, 0)))
                put("pane", 0.0, box(i * R * 0.38, ys - 0.12, 0.03, R * 0.18, 0.14, 0.04, (-math.atan(k), 0, 0)))
    # the cab
    y0 = hb + 0.6
    rc = R * 0.34
    put("panel", 0.08, frustum(oct_(rc), oct_(rc * 1.06), y0, y0 + 1.1))
    put("pane", 0.0, frustum(oct_(rc * 1.06), oct_(rc * 1.2), y0 + 1.1, y0 + 2.8))
    for p, q in zip(oct_(rc * 1.06), oct_(rc * 1.2)):
        put("dark", 0.0, strut((p[0], y0 + 1.1, p[1]), (q[0], y0 + 2.8, q[1]), 0.07, 4))
    put("roof", 0.07, frustum(oct_(rc * 1.24), oct_(rc * 1.24), y0 + 2.8, y0 + 3.4))
    put("dark", 0.03, frustum(oct_(rc * 0.7), oct_(rc * 0.62), y0 + 3.4, y0 + 3.9))
    kcyl(0, 0, rc * 0.97, y0, y0 + 1.1)
    kcyl(0, 0, rc * 1.08, y0 + 1.1, y0 + 2.8)
    kcyl(0, 0, rc * 1.2, y0 + 2.8, y0 + 3.4)
    kcyl(0, 0, rc * 0.62, y0 + 3.4, y0 + 3.9)
    for sx in (-1, 1):
        x, z = sx * s(hb) * 0.7, -s(hb) * 0.7
        put("dark", 0.02, cyl(x, y0 + 3.5, z, 0.07, 7, 5, rt=0.04))
        put("redlamp", 0.0, ball(x, y0 + 7.1, z, 0.22, 8, 6))
    # the porch: two fins and a canopy out from the +z face, the door in a block between them
    zf = s(0.8)
    pw = min(4.8, R * 0.3)
    for sx in (-1, 1):
        put("concrete", 0.06, bx(sx * (pw / 2 + 0.2), 0.8, zf - 2.0, sx * (pw / 2 + 1.0), 6.2, zf + 3.2))
        kbox(sx * (pw / 2 + 0.2), 0.8, zf - 2.0, sx * (pw / 2 + 1.0), 6.2, zf + 3.2)
    put("concrete", 0.06, bx(-pw / 2 - 1.3, 6.2, zf - 1.5, pw / 2 + 1.3, 6.8, zf + 3.6))
    put("armour", 0.05, bx(-pw / 2 - 0.2, 0.8, zf - 2.0, pw / 2 + 0.2, 6.2, zf + 0.4))
    kbox(-pw / 2 - 1.3, 6.2, zf - 1.5, pw / 2 + 1.3, 6.8, zf + 3.6)
    kbox(-pw / 2 - 0.2, 0.8, zf - 2.0, pw / 2 + 0.2, 6.2, zf + 0.4)
    put("tire", 0.0, bx(-pw / 2 + 0.5, 0.85, zf + 0.4, pw / 2 - 0.5, 4.8, zf + 0.42))
    stripes(-pw / 2 + 0.5, pw / 2 - 0.5, 4.9, zf + 0.4, 0.4)
    put("lamp", 0.0, bx(-pw / 2, 6.1, zf + 1.0, pw / 2, 6.2, zf + 2.6))
    put("concrete", 0.03, bx(-pw / 2 - 2.5, 0, zf, pw / 2 + 2.5, 0.8, zf + 7))
    kbox(-pw / 2 - 2.5, 0, zf, pw / 2 + 2.5, 0.8, zf + 7)
    return y0 + 3.9


def barracks_b(L, D, liv):
    """Two-storey barracks of armoured modules (6 m along x, 3.2 tall, D deep), L long; a door and a window to each module
    below, two windows above; a steel walkway along the front at the upper floor on posts, its rail, a stair up the +x end;
    a roof slab whose edge is the faction band. L 30 / D 8 (a base), 18 / 6.5 (a post)."""
    n = round(L / 6)
    w = L / n
    put("concrete", 0.04, bx(-L / 2 - 0.4, 0, -D / 2 - 0.4, L / 2 + 0.4, 0.3, D / 2 + 0.4))
    for f in range(2):
        y = 0.3 + f * 3.2
        for i in range(n):
            x = -L / 2 + i * w
            put("slate", 0.06, bx(x + 0.05, y, -D / 2, x + w - 0.05, y + 3.15, D / 2))
            if f == 0:
                put("tire", 0.0, bx(x + 0.8, y + 0.05, D / 2, x + 2.0, y + 2.3, D / 2 + 0.02))
                put("window", 0.0, bx(x + 3.0, y + 1.2, D / 2, x + w - 0.9, y + 2.1, D / 2 + 0.02))
                put("lamp", 0.0, bx(x + 0.9, y + 2.5, D / 2, x + 1.9, y + 2.6, D / 2 + 0.12))
            else:
                put("tire", 0.0, bx(x + 0.8, y + 0.05, D / 2, x + 2.0, y + 2.3, D / 2 + 0.02))
                put("window", 0.0, bx(x + 3.0, y + 1.2, D / 2, x + w - 0.9, y + 2.1, D / 2 + 0.02))
    yt = 0.3 + 6.4
    put("roof", 0.06, bx(-L / 2 - 0.3, yt, -D / 2 - 0.3, L / 2 + 0.3, yt + 0.4, D / 2 + 0.3))
    kbox(-L / 2, 0.3, -D / 2, L / 2, yt, D / 2)
    kbox(-L / 2 - 0.3, yt, -D / 2 - 0.3, L / 2 + 0.3, yt + 0.4, D / 2 + 0.3)
    band(rect(-L / 2 - 0.3, -D / 2 - 0.3, L / 2 + 0.3, D / 2 + 0.3), rect(-L / 2 - 0.3, -D / 2 - 0.3, L / 2 + 0.3, D / 2 + 0.3), yt + 0.06, yt + 0.34, liv)
    # the walkway and its posts
    yw = 0.3 + 3.2
    put("dark", 0.04, bx(-L / 2, yw - 0.15, D / 2, L / 2 + 1.5, yw, D / 2 + 1.5))
    kbox(-L / 2, yw - 0.15, D / 2, L / 2 + 1.5, yw, D / 2 + 1.5)
    x = -L / 2 + 0.2
    while x < L / 2 + 1.5:
        put("steel", 0.0, strut((x, 0.0, D / 2 + 1.35), (x, yw - 0.15, D / 2 + 1.35), 0.08, 4))
        x += 6.0
    rail("steel", [(-L / 2, yw, D / 2 + 1.42), (L / 2 + 1.42, yw, D / 2 + 1.42), (L / 2 + 1.42, yw, D / 2 + 0.1)], every=1.6)
    # the stair, up the +x end from the back toward the walkway
    run = 4.8
    za = D / 2 - run
    for i in range(12):
        z0 = za + run * i / 12
        put("steel", 0.0, bx(L / 2 + 0.2, 0.3 + (yw - 0.3) * (i + 1) / 12 - 0.06, z0, L / 2 + 1.4, 0.3 + (yw - 0.3) * (i + 1) / 12, z0 + run / 12 + 0.05))
    k = (yw - 0.3) / run                                     # the stringers: on a line just under the treads' middles,
    y0 = 0.19 + k * run * 0.5 / 12                           # from the ground up to the walkway
    zg, zt = za - y0 / k, za + (yw - 0.15 - y0) / k
    for sx in (L / 2 + 0.2, L / 2 + 1.4):
        put("dark", 0.0, strut((sx, 0.0, zg), (sx, yw - 0.15, zt), 0.06, 4))
    rail("steel", [(L / 2 + 1.45, 0.0, zg), (L / 2 + 1.45, yw - 0.04, zt)], every=2.5)
    kslope(L / 2 + 0.2, L / 2 + 1.4, za, 0.3, D / 2, yw, 0.3)


def tower_b(th, liv):
    """The searchlight tower: a round concrete shaft (r 1.5 at the foot, 1.2 at the top) on a plinth, a door at its foot,
    lit slits up the stair; an octagonal cab widening upward with a glazed band, the faction band round its roof; the
    searchlight on the roof at th + 3.2."""
    put("concrete", 0.05, cyl(0, 0.3, 0, 2.4, 0.6, 10))
    put("concrete", 0.1, cyl(0, (th + 0.6) / 2, 0, 1.5, th - 0.6, 14, rt=1.2))
    put("tire", 0.0, bx(-0.6, 0.6, 1.47, 0.6, 2.8, 1.52))
    for i in range(int(th / 5)):
        y = 4 + i * 5
        rr = 1.5 - 0.3 * (y - 0.6) / (th - 0.6)
        a = i * 0.9
        with at(math.sin(a) * rr, math.cos(a) * rr, a):
            put("window", 0.0, bx(-0.12, y, -0.03, 0.12, y + 0.9, 0.02))
    put("panel", 0.06, frustum(oct_(1.7), oct_(2.0), th, th + 0.9))
    put("pane", 0.0, frustum(oct_(2.0), oct_(2.4), th + 0.9, th + 2.4))
    for p, q in zip(oct_(2.0), oct_(2.4)):
        put("dark", 0.0, strut((p[0], th + 0.9, p[1]), (q[0], th + 2.4, q[1]), 0.05, 4))
    put("roof", 0.05, frustum(oct_(2.5), oct_(2.5), th + 2.4, th + 2.9))
    band(oct_(2.5), oct_(2.5), th + 2.5, th + 2.8, liv)
    put("dark", 0.03, cyl(0, th + 3.05, 0, 1.0, 0.3, 10))
    kcyl(0, 0, 1.35, 0.6, th)
    kcyl(0, 0, 2.3, th, th + 2.9)
    kcyl(0, 0, 1.0, th + 2.9, th + 3.2)
    return th + 3.2


def twall(h=7.0, col=True):
    """a precast T-wall panel 1.48 wide: a stem 0.35 thick to h, on a base 0.9 tall and 2.4 deep (col: its colliders; a
    wall run has its own along the whole run)"""
    put("slate", 0.05, bx(-0.74, 0, -1.2, 0.74, 0.9, 1.2))
    put("slate", 0.05, bx(-0.74, 0.9, -0.175, 0.74, h, 0.175))
    if col:
        kbox(-0.74, 0, -1.2, 0.74, 0.9, 1.2)
        kbox(-0.74, 0.9, -0.175, 0.74, h, 0.175)


def wall_b(x0, x1, liv, h=7.0, lamps=True):
    """A run of T-wall from x0 to x1 (outside +z): panels every 1.5 m; the faction band across them on the inside at 4.4 m;
    a steel catwalk behind at 5.6 m on trestles every 6 m (its rail on the open side); red lamps outside."""
    n = max(1, round((x1 - x0) / 1.5))
    for i in range(n):
        with at(x0 + (x1 - x0) * (i + 0.5) / n, 0):
            twall(h, col=False)
    kbox(x0, 0, -1.2, x1, 0.9, 1.2)
    kbox(x0, 0.9, -0.175, x1, h, 0.175)
    put(liv, 0.0, bx(x0 + 0.1, 4.2, -0.19, x1 - 0.1, 4.7, -0.175))
    yc = h - 1.4
    put("dark", 0.03, bx(x0 + 0.3, yc - 0.12, -1.6, x1 - 0.3, yc, -0.2))
    kbox(x0 + 0.3, yc - 0.12, -1.6, x1 - 0.3, yc, -0.2)
    x = x0 + 1.0
    while x < x1 - 0.5:
        put("steel", 0.0, strut((x, 0.0, -1.45), (x, yc - 0.12, -1.45), 0.07, 4))          # (on the ground behind the base)
        put("steel", 0.0, strut((x, yc - 0.12, -1.45), (x, yc - 0.12, -0.2), 0.05, 4))
        x += 6.0
    rail("steel", [(x0 + 0.3, yc, -1.55), (x1 - 0.3, yc, -1.55)], every=2.0)
    if lamps:
        for i in range(int((x1 - x0 - 4) // 14)):
            lamp_box(x0 + 7 + 14 * i, 3.6, 0.175, 0, "redlamp")


def bastion_b(r, liv, top=11.1):
    """A cast concrete gun tower: an octagon battered from 1.1 r to 0.95 r, lit slits round it, the faction band under its
    crisp top edge, from which it tapers straight in to the turret's seat at the middle (top), as the ILMB's towers."""
    rd = r * 0.95
    yd = top - COLLAR - TAPER * (rd - SEAT)
    rv = lambda y: r * 1.1 - r * 0.15 * (y - 1.0) / (yd - 1.0)
    put("concrete", 0.08, frustum(oct_(r * 1.25), oct_(r * 1.25), 0, 1.0))
    put("armour", 0.14, frustum(oct_(r * 1.1), oct_(rd), 1.0, yd))
    kcyl(0, 0, r * 1.25 * 0.96, 0, 1.0)
    kstack(r * 1.1 * 0.96, rd * 0.96, 1.0, yd, 3)
    tilt = -math.atan(r * 0.15 * math.cos(PI / 8) / (yd - 1.0))
    for j in range(8):
        phi = j * PI / 4
        with at(math.cos(phi) * (rv(5.5) * math.cos(PI / 8) + 0.03), math.sin(phi) * (rv(5.5) * math.cos(PI / 8) + 0.03), face_frame(phi)):
            put("tire", 0.0, box(0, 5.5, 0, 0.5, 1.4, 0.06, (tilt, 0, 0)))
            put("pane", 0.0, box(0, 5.5, 0.03, 0.3, 1.1, 0.04, (tilt, 0, 0)))
    band(oct_(rv(yd - 0.7)), oct_(rv(yd - 0.1)), yd - 0.7, yd - 0.1, liv)
    seat(8, rd, yd, top, liv)


def gate_b(half, gw, liv):
    """The gate: two square concrete towers (6 m, 10 tall, battered) either side of a gw opening, the faction band round
    their tops; a sliding steel gate parked open behind the -x wall run; a guard booth under a canopy inside, beside the lane;
    T-wall runs out to the gap's ends."""
    for sx in (-1, 1):
        xc = sx * (gw / 2 + 3)
        with at(xc, 0):
            put("armour", 0.12, frustum(rect(-3, -3, 3, 3), rect(-2.6, -2.6, 2.6, 2.6), 0, 10))
            h0, h1 = 3 - 0.04 * 8.6, 3 - 0.04 * 9.2
            band(rect(-h0, -h0, h0, h0), rect(-h1, -h1, h1, h1), 8.6, 9.2, liv)
            put("concrete", 0.06, bx(-2.9, 10, -2.9, 2.9, 10.6, 2.9))
            put("pane", 0.0, bx(-0.6, 6.0, 2.71, 0.6, 7.4, 2.75))
            lamp_box(-sx * 2.0, 8.0, 2.75, 0, "lamp")
        wall_b(min(sx * (gw / 2 + 6), sx * half), max(sx * (gw / 2 + 6), sx * half), liv, lamps=False)
    # the gate leaf, slid open behind the -x run, on its track
    put("dark", 0.0, bx(-gw / 2 - 12, 0, -2.6, gw / 2, 0.08, -2.2))
    with at(-gw / 2 - 6.5, -2.4):
        put("steel", 0.05, bx(-6.4, 0.2, -0.15, 6.4, 5.2, 0.15))
        for i in range(5):
            put("panel", 0.0, bx(-6.4 + i * 3.2, 0.2, -0.17, -6.4 + i * 3.2 + 0.25, 5.2, 0.17))
        stripes(-6.4, 6.4, 5.2, 0.15, 0.3, 16)
    # the booth and its canopy
    with at(gw / 2 + 3, -10):
        put("concrete", 0.03, bx(-2.0, 0, -5, 2.0, 0.3, 5))
        put("slate", 0.05, bx(-1.3, 0.3, -1.3, 1.3, 2.9, 1.3))
        put("pane", 0.0, bx(-1.31, 1.4, -1.0, 1.31, 2.4, 1.0))
        for sx in (-1, 1):
            for sz in (-1, 1):
                put("steel", 0.0, strut((sx * 1.8, 0.3, sz * 4.6), (sx * 1.8, 4.6, sz * 4.6), 0.1, 6))
        put("roof", 0.05, bx(-2.4, 4.6, -5.2, 2.4, 5.0, 5.2))
        band(rect(-2.4, -5.2, 2.4, 5.2), rect(-2.4, -5.2, 2.4, 5.2), 4.65, 4.95, liv)
        put("lamp", 0.0, bx(-1.6, 4.5, -4.6, 1.6, 4.6, 4.6))


def teeth_b(n=5, rows=2):
    """dragon's teeth: concrete frusta 1.4 m at the foot, 1.3 tall, in staggered rows along x"""
    for k in range(rows):
        for i in range(n):
            x = (i - (n - 1) / 2) * 2.4 + (1.2 if k % 2 else 0)
            put("concrete", 0.04, frustum(rect(x - 0.7, k * 2.4 - 0.7, x + 0.7, k * 2.4 + 0.7), rect(x - 0.22, k * 2.4 - 0.22, x + 0.22, k * 2.4 + 0.22), 0, 1.3))
            kstack(0.65, 0.28, 0, 1.3, 2, x, k * 2.4)


def jersey(L=6.0):
    """a run of jersey barriers along x, each 3 m"""
    prof = [(-0.3, 0), (0.3, 0), (0.3, 0.1), (0.1, 0.35), (0.1, 0.8), (-0.1, 0.8), (-0.1, 0.35), (-0.3, 0.1)]
    n = max(1, round(L / 3))
    for i in range(n):
        put("concrete", 0.03, xf(extrude(prof, L / n - 0.06, "x"), ((i + 0.5) * L / n - L / 2, 0, 0)))
    kbox(-L / 2, 0, -0.3, L / 2, 0.8, 0.3)


def fuel_b(liv):
    """two upright tanks with domed tops on a concrete bund (a low wall round them), a stair and rail over the bund"""
    put("concrete", 0.04, bx(-7, 0, -4.2, 7, 0.2, 4.2))
    for x0, z0, x1, z1 in ((-7, -4.2, 7, -3.8), (-7, 3.8, 7, 4.2), (-7, -3.8, -6.6, 3.8), (6.6, -3.8, 7, 3.8)):
        put("concrete", 0.04, bx(x0, 0.2, z0, x1, 1.1, z1))
        kbox(x0, 0.2, z0, x1, 1.1, z1)
    for sx in (-1, 1):
        x = sx * 3.2
        put("light", 0.08, cyl(x, 3.2, 0, 2.6, 6.0, 16))
        put("light", 0.06, ball(x, 6.2, 0, 2.6, 16, 6, (1, 0.3, 1)))
        kcyl(x, 0, 2.6, 0.2, 6.2)
        kcyl(x, 0, 1.9, 6.2, 6.9)
        put(liv, 0.0, xf(ring_band(2.6, -0.3, 0.3, 16), (x, 4.6, 0)))
        put("steel", 0.0, path_tube([(x, 0.6, 2.6), (x, 0.6, 3.4), (x * 0.3, 0.6, 3.4)], 0.12, 6))
    put("slate", 0.04, bx(-1.0, 0.2, 2.6, 1.0, 1.8, 3.6))
    kbox(-1.0, 0.2, 2.6, 1.0, 1.8, 3.6)


def magazine_b(liv, n=4):
    """a container magazine: two stacks of two standard cargo containers in a U of T-walls open to +z"""
    for i in range(6):
        with at(-4.5 + i * 1.5, -5.6):
            twall(4.0)
    for sx in (-1, 1):
        for i in range(6):
            with at(sx * 5.4, -4.5 + i * 1.5, PI / 2):
                twall(4.0)
    for sx in (-1, 1):
        with at(sx * 1.95, -0.5):
            containers(2)


def pier_b():
    """where two runs of T-wall meet at an angle: a cast concrete column over the joint, on a footing, capped"""
    put("slate", 0.05, frustum(oct_(2.0), oct_(2.0), 0, 0.9))
    put("armour", 0.08, frustum(oct_(1.5), oct_(1.3), 0.9, 7.6))
    put("concrete", 0.05, frustum(oct_(1.45), oct_(1.45), 7.6, 7.9))
    kcyl(0, 0, 1.9, 0, 0.9)
    kstack(1.45, 1.25, 0.9, 7.6, 2)
    kcyl(0, 0, 1.4, 7.6, 7.9)


# =====================================================================================================================
# the motor bays

def motor_a(n, liv, L=22.0, apron=12.0):
    """A's motor bay: a wide, low arch (an ellipse rx = 3.75 n + 3, ry = 6 + 0.5 n; 22 m deep) banked with regolith up its
    sides and over its back; a steel end wall with n roller doors (5.6 m wide, 4.6 tall), the faction band over them, a lamp
    over each; a concrete apron (12 m) out with the bays' lines painted on it; a vent."""
    rx, ry = 3.75 * n + 3.0, 6.0 + 0.5 * n
    k = ry / rx
    put("concrete", 0.04, bx(-rx - 0.5, 0, -L / 2 - 0.5, rx + 0.5, 0.3, L / 2 + 0.5))
    with at(0, 0, 0, 0.3):
        put("panel", 0.1, xf(half_tube(rx, rx - 0.25, -L / 2, L / 2, 24), s=(1, k, 1)))
        z = -L / 2 + 1.5
        while z < L / 2 - 0.5:
            put("steel", 0.015, xf(xf(sector([(rx - 0.02, -0.12), (rx + 0.1, -0.12), (rx + 0.1, 0.12), (rx - 0.02, 0.12)], 0, PI, 24), (0, 0, z), (-PI / 2, 0, 0)), s=(1, k, 1)))
            z += 3.0
        put("metal", 0.06, xf(half_disc(rx - 0.05, L / 2 - 0.1, 0.2, 24), s=(1, k, 1)))
        put("metal", 0.06, xf(half_disc(rx - 0.05, -L / 2 + 0.1, 0.2, 24), s=(1, k, 1)))
        for i in range(n):
            xc = (i - (n - 1) / 2) * 7.5
            put("plate", 0.03, bx(xc - 2.8, 0, L / 2, xc + 2.8, 4.6, L / 2 + 0.12))
            for j in range(1, 6):
                put("dark", 0.0, bx(xc - 2.75, j * 0.76, L / 2 + 0.12, xc + 2.75, j * 0.76 + 0.05, L / 2 + 0.13))
            put("lamp", 0.0, bx(xc - 0.6, 5.0, L / 2, xc + 0.6, 5.12, L / 2 + 0.3))
        span = n * 3.75 - 0.8
        put(liv, 0.0, bx(-span, 4.7, L / 2, span, 4.95, L / 2 + 0.02))
    kprofile([(rx * math.cos(PI * i / 12), 0.3 + ry * math.sin(PI * i / 12)) for i in range(13)], -L / 2, L / 2, 0.6)
    for zc in (L / 2 - 0.1, -L / 2 + 0.1):                    # the end walls (the arch is shut)
        for j in range(3):
            wj = rx * math.sqrt(1 - ((j + 0.8) / 3) ** 2)
            kbox(-wj, 0.3 + ry * j / 3, zc - 0.15, wj, 0.3 + ry * (j + 1) / 3, zc + 0.15)
    yb = 0.3 + 0.6 * ry
    put("regolith", 0.1, frustum(rect(-rx - 3.4, -L / 2 - 3.4, rx + 3.4, L / 2 - 1.0), rect(-0.84 * rx, -L / 2 - 0.5, 0.84 * rx, L / 2 - 1.0 - 0.55 * ry), 0, yb))
    kfrustum(rect(-rx - 3.4, -L / 2 - 3.4, rx + 3.4, L / 2 - 1.0), rect(-0.84 * rx, -L / 2 - 0.5, 0.84 * rx, L / 2 - 1.0 - 0.55 * ry), 0, yb, thick=1.2, cap=False)   # (its top is under the arch)
    put("concrete", 0.03, bx(-rx - 1, 0, L / 2, rx + 1, 0.3, L / 2 + apron))
    for i in range(n + 1):
        xl = (i - n / 2) * 7.5
        put("hazard", 0.0, bx(xl - 0.08, 0.3, L / 2 + 0.5, xl + 0.08, 0.31, L / 2 + apron - 1))
    put("steel", 0.03, cyl(0, 0.3 + ry + 0.5, -L / 2 + 4, 0.35, 1.6, 8))
    put("steel", 0.03, cyl(0, 0.3 + ry + 1.35, -L / 2 + 4, 0.7, 0.25, 8, rt=0.45))
    kcyl(0, -L / 2 + 4, 0.55, 0.3 + ry - 0.3, 0.3 + ry + 1.47)


def motor_b(n, liv):
    """B's motor bay: a steel shed n bays wide (7 m each), 16 deep, 7.5 tall, on a slab; a roller door to each bay (5.6 by
    5.2) between steel pilasters, a lamp over each, a clerestory band over them; a roof whose fascia is the faction band; a
    lean-to office on its +x side; a concrete apron 12 m out with the bays' lines."""
    W, D, H = n * 7.0 + 1.0, 16.0, 7.5
    put("concrete", 0.04, bx(-W / 2 - 0.4, 0, -D / 2 - 0.4, W / 2 + 0.4, 0.3, D / 2 + 0.4))
    put("slate", 0.1, bx(-W / 2, 0.3, -D / 2, W / 2, H, D / 2))
    for i in range(n + 1):
        xp = (i - n / 2) * 7.0
        put("steel", 0.03, bx(xp - 0.3, 0.3, D / 2, xp + 0.3, H, D / 2 + 0.3))
    for i in range(n):
        xc = (i - (n - 1) / 2) * 7.0
        put("plate", 0.03, bx(xc - 2.8, 0.3, D / 2, xc + 2.8, 5.5, D / 2 + 0.1))
        for j in range(1, 6):
            put("dark", 0.0, bx(xc - 2.75, 0.3 + j * 0.86, D / 2 + 0.1, xc + 2.75, 0.3 + j * 0.86 + 0.05, D / 2 + 0.11))
        put("lamp", 0.0, bx(xc - 0.6, 5.7, D / 2, xc + 0.6, 5.82, D / 2 + 0.3))
        put("window", 0.0, bx(xc - 2.6, 6.2, D / 2, xc + 2.6, 6.8, D / 2 + 0.02))
    put("roof", 0.06, bx(-W / 2 - 0.3, H, -D / 2 - 0.3, W / 2 + 0.3, H + 0.45, D / 2 + 0.6))
    kbox(-W / 2, 0.3, -D / 2, W / 2, H, D / 2 + 0.3)
    kbox(-W / 2 - 0.3, H, -D / 2 - 0.3, W / 2 + 0.3, H + 0.45, D / 2 + 0.6)
    band(rect(-W / 2 - 0.3, -D / 2 - 0.3, W / 2 + 0.3, D / 2 + 0.6), rect(-W / 2 - 0.3, -D / 2 - 0.3, W / 2 + 0.3, D / 2 + 0.6), H + 0.08, H + 0.37, liv)
    with at(W / 2 + 2.5, -1):                                                          # the office
        put("slate", 0.06, bx(-2.5, 0.3, -5, 2.5, 3.9, 5))
        put("roof", 0.04, bx(-2.7, 3.9, -5.2, 2.8, 4.2, 5.2))
        kbox(-2.5, 0.3, -5, 2.5, 3.9, 5)
        kbox(-2.7, 3.9, -5.2, 2.8, 4.2, 5.2)
        put("tire", 0.0, bx(-0.6, 0.3, 5, 0.6, 2.5, 5.02))
        put("window", 0.0, bx(1.0, 1.5, 5, 2.1, 2.5, 5.02))
        put("window", 0.0, bx(2.5, 1.5, -3.5, 2.52, 2.5, 3.5))
    put("concrete", 0.03, bx(-W / 2 - 0.4, 0, D / 2, W / 2 + 0.4, 0.3, D / 2 + 12))
    for i in range(n + 1):
        xl = (i - n / 2) * 7.0
        put("hazard", 0.0, bx(xl - 0.08, 0.3, D / 2 + 0.5, xl + 0.08, 0.31, D / 2 + 11))


@contextmanager
def scaled(s):
    """build the pieces inside s times their size (a building scaled whole, as the game's Kit frames do)"""
    _M.append(_M[-1] @ Matrix.Scale(s, 4))
    try:
        yield
    finally:
        _M.pop()
