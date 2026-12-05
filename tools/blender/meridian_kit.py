# The Meridian Exchange kit, two drafts (docs/meridian-proposals): the pieces the Exchange's own buildings are built from
# (all code-built today: settlements.js buildMeridian, tradeHall). proposals/meridian.py stands the Exchange up from them on
# layout A of docs/meridian-layouts.md ("The Bourse"), which is the game's plan and stays.
#
#   A, "Bourse": the stepped tower made whole. Three octagonal tiers of white stone with ribbon windows, pilasters and
#      corner piers, a cyan cornice at each setback; the ticker on its collar under a canopy hung from the tier above; a
#      glazed lantern, the turning crown of boards and a gilt spire. A six-column portico with a pediment carrying the gilt
#      globe. The trade hall a north-light hall behind a colonnade, its door under a pediment; the gate a pair of stepped
#      pylons and an attic beam with a gilt globe; the plaza paved in rings.
#   B, "Spire": glass and white steel. A two-storey round trading floor with the ticker running round its parapet, and on
#      it a tower of twelve floors that taper and turn an eighth of a turn as they rise, glass between white floor edges,
#      eight columns following the twist; on top a lattice globe of gilt meridians (the Exchange's emblem) that turns. A
#      cantilevered glass canopy over the doors. The trade hall a glazed barrel vault on white steel arches, a smaller
#      vault crossing it for the door; the gate one great ring standing across the avenue, a meridian, the name hung in it;
#      the plaza paved with gilt meridian lines.
#
# Both: Meridian's palette (white and cream, cyan trim, navy boards, gold; style.md), glass as the game's self-lit glass, the
# names and the ticker as the game's canvas (here a navy board or drum with lit dashes for the lettering), the plaza for
# the fountain (casino.glb, kept), banners on poles along the avenue. No wood in vacuum: benches and frames are aluminium,
# the bronze door frames of today gold-anodised.
#
# exec() it with REPO and COLL set; it execs military_kit.py (and so kepler_kit.py) for the frame (at), put(), the shapes,
# the collider and mark helpers. three.js axes, metres. Each piece is built at the origin of the current frame, its front
# (door) toward +z. The drafts have no colliders or pivots (the collider calls are no-ops while BUILD[0] is unset).

import math, os

exec(open(os.path.join(REPO, "tools", "blender", "military_kit.py"), encoding="utf-8").read(), globals())

MER_HEX = {
    "cyan": 0x2EC4FF, "navy": 0x1B3A8F, "board": 0x0D1A33, "stone": 0xF3EEE4, "stone2": 0xE4DFEC, "pave2": 0xB9B3CA,
    "cyan_lit": 0x2EC4FF, "ticker": 0xFFD23F,
}
HEX.update(MER_HEX)
GLOW_SLOTS.update({"cyan_lit": 3.0, "ticker": 3.0})
SLOT_COLORS.update({k: S(v) for k, v in MER_HEX.items()})

TIERS = [(18.0, 15.0), (14.0, 13.5), (10.5, 13.5)]   # today's tower: each tier's vertex radius and height, a 0.9 band between
PLINTH = 1.6


def octo(r, a=0.0):
    """an octagon's corners [(x, z)] at vertex radius r, a flat toward +z when a is 0, turned by a"""
    return ngon(r, 8, PI / 8 + a)


def faces8(r):
    """each face of octo(r) as (yaw toward it, its distance out, its width)"""
    return [(i * PI / 4, r * math.cos(PI / 8), 2 * r * math.sin(PI / 8)) for i in range(8)]


def sign(text, y, z, w, h=None, back=False):
    """a name board on a face at z (facing +z), w wide, its foot at y: the game's canvas text (a `sign` mark); here a navy
    board with lit dashes for the letters. back: a second board facing -z, on the face's other side"""
    h = h or w / 8
    if BUILD[0]:
        with at(0, z):
            mark("sign", y, text=text, w=w, h=h, back=int(back), yaw=round(_yaw(), 4))
        return
    for s in ((1, -1) if back else (1,)):
        with at(0, 0, 0 if s > 0 else PI):
            zz = z if s > 0 else -z
            put("board", 0.02, bx(-w / 2, y, zz, w / 2, y + h, zz + 0.08))
            n = max(1, len(text))
            cw = w * 0.86 / n
            for i, ch in enumerate(text):
                if ch == " ":
                    continue
                x0 = -w * 0.43 + i * cw
                put("cyan_lit", 0.0, bx(x0 + cw * 0.15, y + h * 0.28, zz + 0.08, x0 + cw * 0.85, y + h * 0.72, zz + 0.09))


def ticker_drum(r, y, h, seg=64, speed=0.014):
    """the live price ticker: in the game a canvas drum (settlements.js ticker; a `ticker` mark, `speed` its scroll, the
    sign the way it runs), here a navy drum with lit gold dashes"""
    if BUILD[0]:
        mark("ticker", y, r=r, h=h, speed=speed)
        return
    put("board", 0.0, sector([(r - 0.06, y), (r, y), (r, y + h), (r - 0.06, y + h)], 0, TAU, seg))
    n = seg * 2
    for i in range(n):
        if i % 6 == 5:
            continue
        a = TAU * i / n
        put("ticker", 0.0, sector([(r + 0.004, y + h * 0.3), (r + 0.012, y + h * 0.3), (r + 0.012, y + h * 0.7), (r + 0.004, y + h * 0.7)], a, a + TAU / n * 0.7, 1))


def blinker(y, r=0.5):
    """a red aircraft lamp (the game's blinker; a `blinker` mark)"""
    if BUILD[0]:
        mark("blinker", y, r=r)
        return
    put("redlamp", 0.0, ball(0, y, 0, r, 10, 7))


def banner_pole(h=12.0, b=False):
    """a banner on a pole, hung toward +x: A a cyan cloth-plate on a cross-arm with a gold band and the globe, B a tall
    cyan blade beside a white mast with a lamp on top"""
    put("concrete", 0.02, cyl(0, 0.2, 0, 0.45, 0.4, 10))
    if not b:
        put("dark", 0.02, cyl(0, h / 2, 0, 0.14, h, 8, rt=0.11))
        put("gold", 0.01, ball(0, h + 0.15, 0, 0.25, 8, 6))
        put("dark", 0.0, strut((0, h - 0.6, 0), (2.35, h - 0.6, 0), 0.05, 5))
        put("cyan", 0.03, bx(0.15, h - 7.0, -0.05, 2.35, h - 0.64, 0.05))
        put("gold", 0.0, bx(0.15, h - 2.0, 0.05, 2.35, h - 1.6, 0.06))
        put("gold", 0.0, bx(0.15, h - 2.0, -0.06, 2.35, h - 1.6, -0.05))
        for s in (1, -1):
            put("navy", 0.0, disc(1.25, h - 4.3, s * 0.055, 0.6, 0.01, 0 if s > 0 else PI, 16))
            put("gold", 0.0, xf(torus(0.6, 0.04, 16, 4), (1.25, h - 4.3, s * 0.06), (PI / 2, 0, 0)))
    else:
        put("stone", 0.02, cyl(0, h / 2, 0, 0.16, h, 8, rt=0.1))
        put("lamp", 0.0, ball(0, h + 0.25, 0, 0.3, 8, 6))
        put("cyan", 0.03, bx(0.08, h - 9.0, -0.04, 1.36, h - 0.8, 0.04))
        put("gold", 0.0, bx(0.08, h - 9.0, -0.05, 0.28, h - 0.8, 0.05))
        for s in (1, -1):
            put("stone", 0.0, disc(0.86, h - 2.6, s * 0.045, 0.38, 0.01, 0 if s > 0 else PI, 16))
    kcyl(0, 0, 0.2, 0, h)


def bench_metal(L=2.6):
    """an aluminium bench, its seat navy"""
    for sx in (-1, 1):
        put("alu", 0.02, bx(sx * L / 2 - 0.12 * sx - 0.06, 0, -0.3, sx * L / 2 - 0.12 * sx + 0.06, 0.42, 0.3))
    put("navy", 0.02, bx(-L / 2, 0.42, -0.3, L / 2, 0.5, 0.3))
    put("alu", 0.0, bx(-L / 2, 0.5, -0.32, L / 2, 0.95, -0.26))


def columns(xs, z, y0, y1, r=0.65):
    """round columns with square bases and capitals"""
    for x in xs:
        put("stone", 0.05, cyl(x, (y0 + y1) / 2, z, r * 0.88, y1 - y0 - 0.8, 16, rt=r * 0.8))
        put("stone2", 0.02, bx(x - r * 1.3, y0, z - r * 1.3, x + r * 1.3, y0 + 0.4, z + r * 1.3))
        put("stone2", 0.02, bx(x - r * 1.3, y1 - 0.4, z - r * 1.3, x + r * 1.3, y1, z + r * 1.3))
        put("gold", 0.0, cyl(x, y1 - 0.5, z, r * 0.84, 0.2, 16))
        kcyl(x, z, r, y0, y1)


def globe(r, rod=0.05, slot="gold", n=4):
    """the Exchange's mark in the round: n meridians, the equator and two parallels, at the frame's origin"""
    for i in range(n):
        put(slot, 0.02, vring(0, 0, 0, r, rod, PI * i / n, 28))
    put(slot, 0.02, ring(r, rod, 0, 28, 5))
    for s in (-1, 1):
        put(slot, 0.02, ring(r * math.cos(0.7), rod, s * r * math.sin(0.7), 24, 5))


def steps(x0, x1, z0, y0, n, rise=0.4, tread=1.0, slot="stone2"):
    """a flight of n steps down toward +z from a landing at y0 whose edge is z0"""
    for i in range(n):
        put(slot, 0.03, bx(x0, 0, z0 + i * tread, x1, y0 - i * rise, z0 + (i + 1) * tread))
        kbox(x0, 0, z0 + i * tread, x1, y0 - i * rise, z0 + (i + 1) * tread)


# =====================================================================================================================
# DRAFT A, "Bourse"

def tower_a():
    """the trading tower: plinth, three stepped octagonal tiers, the ticker on the first setback, lantern, crown, spire; the
    portico on its +z flat. Returns the ticker's height (TY) and the crown's base"""
    put("concrete", 0.12, frustum(octo(24.0), octo(23.0), 0, PLINTH))
    for i in range(3):                                                              # the plinth's steps, all round
        put("stone2", 0.04, frustum(octo(24.0 + 0.9 * (i + 1)), octo(24.0 + 0.9 * (i + 1)), 0, PLINTH - 0.4 * (i + 1)))
    kcyl(0, 0, 23.0, 0, PLINTH)
    y = PLINTH
    tops = []
    for ti, (R, H) in enumerate(TIERS):
        y0, y1 = y, y + H
        put("stone", 0.14, frustum(octo(R), octo(R), y0, y1))
        kcyl(0, 0, R * 0.96, y0, y1)
        floors = int((H - 0.6) // 3.6)
        for yaw, ap, wd in faces8(R):
            with at(0, 0, yaw):
                # ribbon windows, flush; a pilaster every 2.6 m between them; the face's door storey left to the portico
                for f in range(floors):
                    wy = y0 + 1.1 + f * 3.6
                    if ti == 0 and f == 0 and yaw == 0:
                        continue
                    put("pane", 0.0, bx(-wd / 2 + 1.0, wy, ap - 0.01, wd / 2 - 1.0, wy + 2.1, ap + 0.004))
                n = max(2, round((wd - 2.0) / 2.6))
                for k in range(1, n):
                    x = -wd / 2 + 1.0 + (wd - 2.0) * k / n
                    put("stone", 0.015, bx(x - 0.18, y0 + (0.9 if ti == 0 and yaw == 0 else 0.6), ap - 0.05, x + 0.18, y1 - 0.4, ap + 0.32))
                put("gold", 0.0, bx(-wd / 2 + 0.9, y1 - 0.55, ap - 0.01, wd / 2 - 0.9, y1 - 0.43, ap + 0.004))
        for i, (cx, cz) in enumerate(octo(R)):                                     # corner piers
            a = math.atan2(cx, cz)
            with at(cx * 0.985, cz * 0.985, a):
                put("stone", 0.05, bx(-0.8, y0, -0.8, 0.8, y1 + 0.3, 0.5))
        tops.append(y1)
        y = y1 + 0.9
        if ti > 0:                                                                  # the setback's cornice
            put("cyan", 0.06, frustum(octo(R + 0.9), octo(R + 0.9), y1, y1 + 0.9))
            put("gold", 0.0, frustum(octo(R + 0.905), octo(R + 0.905), y1 + 0.12, y1 + 0.24))
    TY = tops[0]
    # the ticker's collar (round, wider than the tier's corners), the drum, its canopy hung from the second tier
    put("cyan", 0.06, cyl(0, TY + 0.45, 0, 19.6, 0.9, 48))
    ticker_drum(19.8, TY + 1.0, 2.6)
    put("cyan", 0.03, sector([(13.9, TY + 3.75), (20.0, TY + 3.75), (20.0, TY + 4.15), (13.9, TY + 4.15)], 0, TAU, 48))
    put("navy", 0.0, sector([(13.9, TY + 3.7), (20.0, TY + 3.7), (20.0, TY + 3.75), (13.9, TY + 3.75)], 0, TAU, 48))
    put("gold", 0.0, sector([(20.0, TY + 3.75), (20.03, TY + 3.75), (20.03, TY + 4.15), (20.0, TY + 4.15)], 0, TAU, 48))
    R2 = TIERS[1][0] * math.cos(PI / 8)
    for i in range(16):
        a = TAU * (i + 0.5) / 16
        s, c = math.sin(a), math.cos(a)
        rin = R2 / math.cos(((a + PI / 8) % (PI / 4)) - PI / 8)
        put("dark", 0.0, strut((s * rin, TY + 8.5, c * rin), (s * 19.7, TY + 4.15, c * 19.7), 0.06, 4))
    # the top: a cornice, a glazed lantern ringed by white ribs, the cyan cone, the crown's boards, a gilt spire
    yt = tops[2] + 0.9
    put("stone", 0.06, frustum(octo(9.0), octo(9.0), yt, yt + 0.6))
    put("pane", 0.0, frustum(octo(7.4), octo(7.4), yt + 0.6, yt + 4.0))
    for cx, cz in octo(7.55):
        put("stone", 0.03, bx(cx - 0.3, yt + 0.6, cz - 0.3, cx + 0.3, yt + 4.0, cz + 0.3))
    put("stone", 0.06, frustum(octo(8.0), octo(8.0), yt + 4.0, yt + 4.6))
    yc = yt + 4.6
    put("cyan", 0.1, cyl(0, yc + 4.5, 0, 6.5, 9.0, 8, rt=3.4, rot=(0, PI / 8, 0)))
    put("gold", 0.02, cyl(0, yc + 9.2, 0, 3.6, 0.4, 16))
    put("gold", 0.04, cyl(0, yc + 13.4, 0, 0.6, 8.0, 8, rt=0.18))
    put("gold", 0.02, ball(0, yc + 11.0, 0, 0.9, 10, 7))
    blinker(yc + 17.9, 0.6)
    crown_boards(yc + 1.2)
    kcyl(0, 0, 7.6, yt, yc)
    kcyl(0, 0, 5.0, yc, yc + 9)
    portico_a(TIERS[0][0] * math.cos(PI / 8))
    return TY


def crown_boards(y):
    """today's crown: four navy boards with lit faces round the cone (in the game it turns: a `spin` mark)"""
    with turning("spin"):
        put("navy", 0.03, cyl(0, y + 1.65, 0, 5.75, 0.5, 16))                     # the collar it turns on, round the cone
        for i in range(4):
            a = TAU * i / 4
            put("dark", 0.0, strut((math.sin(a) * 5.6, y + 1.65, math.cos(a) * 5.6), (math.sin(a) * 6.7, y + 1.65, math.cos(a) * 6.7), 0.12, 6))
        for i in range(4):
            a = TAU * i / 4
            with at(math.sin(a) * 6.9, math.cos(a) * 6.9, a):
                put("navy", 0.05, bx(-3.4, y, -0.22, 3.4, y + 3.3, 0.22))
                put("cyan_lit", 0.0, bx(-3.1, y + 0.45, 0.22, 3.1, y + 2.85, 0.235))


def portico_a(fz):
    """six columns on a podium with steps, entablature and pediment, the name; gold-framed glass doors under a lit
    transom; banners each side"""
    put("concrete", 0.06, bx(-9.5, 0, fz - 0.2, 9.5, PLINTH, fz + 6.8))
    kbox(-9.5, 0, fz - 0.2, 9.5, PLINTH, fz + 6.8)
    steps(-9.5, 9.5, fz + 6.8, PLINTH - 0.4, 3)
    columns([-7.5 + i * 3 for i in range(6)], fz + 5.2, PLINTH, 11.0)
    put("stone", 0.08, bx(-9.7, 11.0, fz - 0.1, 9.7, 12.8, fz + 6.4))
    put("cyan", 0.03, bx(-9.8, 12.8, fz - 0.1, 9.8, 13.15, fz + 6.5))
    put("gold", 0.0, bx(-9.71, 11.05, fz + 6.4, 9.71, 11.2, fz + 6.405))
    kbox(-9.7, 11.0, fz - 0.1, 9.7, 13.15, fz + 6.5)
    put("stone", 0.08, xf(extrude([(-9.8, 0.0), (9.8, 0.0), (0.0, 3.2)], 6.3, "z"), (0, 13.15, fz + 3.1)))
    put("stone2", 0.0, xf(extrude([(-8.2, 0.35), (8.2, 0.35), (0.0, 2.75)], 0.01, "z"), (0, 13.15, fz + 6.25)))
    with at(0, fz + 6.32, 0, 14.5):
        put("navy", 0.0, disc(0, 0, 0, 1.0, 0.04, 0, 20))
        with at(0, 0.35):
            globe(0.95, 0.06)
    sign("MERIDIAN EXCHANGE", 11.3, fz + 6.4, 15.0, 1.3)
    # doors: gold frame, four glass leaves, a lit transom
    put("gold", 0.03, bx(-4.75, PLINTH, fz - 0.05, 4.75, 9.0, fz + 0.35))
    put("dark", 0.0, bx(-4.45, PLINTH, fz + 0.35, 4.45, 8.7, fz + 0.36))
    for i in range(4):
        put("pane", 0.0, bx(-4.3 + i * 2.2, PLINTH + 0.3, fz + 0.36, -2.3 + i * 2.2, PLINTH + 5.9, fz + 0.37))
    put("lamp", 0.0, bx(-4.3, 7.7, fz + 0.36, 4.3, 8.6, fz + 0.37))
    for sx in (-1, 1):
        with at(sx * 11.5, fz + 6, 0 if sx > 0 else PI):
            banner_pole(12.0)


def hall_a(L=56.0, D=24.0, name="TRADE HALL"):
    """the trade hall, L along x, D deep: a north-light hall (four teeth glazed toward +z) behind a colonnade the length of
    its +z face, a pediment over the doors at its middle; three loading doors at the back"""
    H, P = 7.0, 0.6
    zf = D / 2 - 3.6                                    # the hall's front wall, behind the colonnade
    put("concrete", 0.08, bx(-L / 2 - 0.6, 0, -D / 2 - 0.6, L / 2 + 0.6, P, D / 2 + 0.6))
    put("stone", 0.14, bx(-L / 2, P, -D / 2, L / 2, P + H, zf))
    put("cyan", 0.03, bx(-L / 2 - 0.06, P + H - 1.9, -D / 2 - 0.06, L / 2 + 0.06, P + H - 1.3, zf + 0.06))
    kbox(-L / 2, 0, -D / 2, L / 2, P + H, zf)
    # the roof: four teeth across the depth, each rising toward +z and glazed on its upright face
    rise, n = 3.2, 4
    tw = (zf + D / 2) / n
    for i in range(n):
        z0 = -D / 2 + i * tw
        put("light", 0.1, xf(extrude([(z0, 0.0), (z0 + tw, rise), (z0 + tw, 0.0)], L, "x"), (0, P + H, 0)))
        put("pane", 0.0, bx(-L / 2 + 1.0, P + H + 0.35, z0 + tw - 0.01, L / 2 - 1.0, P + H + rise - 0.35, z0 + tw + 0.004))
        kslope(-L / 2, L / 2, z0, P + H, z0 + tw, P + H + rise, 0.6)
    # ends: tall windows
    for sx in (-1, 1):
        for k in range(4):
            z = -D / 2 + 2.5 + k * (zf + D / 2 - 5) / 3
            put("pane", 0.0, xf(bx(-0.004, P + 1.2, z - 0.9, 0.01, P + H - 2.4, z + 0.9), (sx * L / 2, 0, 0)))
    # the colonnade: columns every 4 m, an entablature and a flat roof back to the wall, the floor a step up
    put("stone2", 0.04, bx(-L / 2, P, zf, L / 2, P + 0.3, D / 2))
    kbox(-L / 2, 0, zf, L / 2, P + 0.3, D / 2)
    xs = [-L / 2 + 2 + 4 * i for i in range(int((L - 4) // 4) + 1)]
    columns([x for x in xs if abs(x) > 5], D / 2 - 1.0, P + 0.3, P + H - 0.6, 0.5)
    put("stone", 0.08, bx(-L / 2, P + H - 0.6, zf, L / 2, P + H + 0.6, D / 2))
    put("cyan", 0.03, bx(-L / 2 - 0.05, P + H + 0.6, zf, L / 2 + 0.05, P + H + 0.9, D / 2 + 0.05))
    kbox(-L / 2, P + H - 0.6, zf, L / 2, P + H + 0.9, D / 2)
    # the door: four columns closer set, a pediment, the name, three gold-framed glass doors in the wall
    columns([-3.6, -1.2, 1.2, 3.6], D / 2 - 1.0, P + 0.3, P + H - 0.6, 0.5)
    put("stone", 0.08, xf(extrude([(-6.4, 0.0), (6.4, 0.0), (0.0, 2.4)], 3.6, "z"), (0, P + H + 0.9, zf + 1.8)))
    sign(name, P + H - 0.5, D / 2, 9.0, 1.0)
    for x in (-3.0, 0.0, 3.0):
        put("gold", 0.02, bx(x - 1.25, P + 0.3, zf, x + 1.25, P + 4.4, zf + 0.12))
        put("pane", 0.0, bx(x - 1.05, P + 0.3, zf + 0.12, x + 1.05, P + 4.2, zf + 0.13))
    for x in (-18.0, 18.0):                                                       # windows under the colonnade
        put("pane", 0.0, bx(x - 6, P + 1.4, zf, x + 6, P + 4.6, zf + 0.006))
    back_docks(L, D, P, H)


def back_docks(L, D, P, H):
    """three loading doors in the back wall (-z, H high), yellow-barred, under a steel canopy, a concrete dock"""
    dh, yc, ys = min(4.6, H - 1.4), P + min(5.3, H - 0.9), P + min(6.6, H - 0.15)
    for x in (-L / 4, 0.0, L / 4):
        with at(x, -D / 2, PI):
            put("panel", 0.03, bx(-3.0, P, -0.1, 3.0, P + dh, 0.25))
            for j in range(3):
                put("hazard", 0.0, bx(-3.0, P + 1.0 + j * (dh - 1.2) / 2, 0.25, 3.0, P + 1.25 + j * (dh - 1.2) / 2, 0.27))
            put("steel", 0.03, bx(-4.0, yc, 0.0, 4.0, yc + 0.25, 2.6))
            for sx in (-1, 1):
                put("dark", 0.0, strut((sx * 3.6, ys, 0.05), (sx * 3.6, yc + 0.25, 2.5), 0.04, 4))
            put("lamp", 0.0, bx(-0.6, yc - 0.1, 1.4, 0.6, yc, 1.9))
            put("concrete", 0.04, bx(-3.6, 0, 0.6, 3.6, 1.1, 3.6))
            kbox(-4.0, yc, 0.0, 4.0, yc + 0.25, 2.6)


def gate_a(half=14.5, H=11.0):
    """two stepped pylons either side of the avenue, an attic beam with the name both sides, a gilt globe on its middle"""
    for sx in (-1, 1):
        with at(sx * half, 0):
            put("concrete", 0.05, bx(-2.4, 0, -2.4, 2.4, 0.8, 2.4))
            put("stone", 0.1, bx(-1.6, 0.8, -1.6, 1.6, H + 3.6, 1.6))
            put("cyan", 0.03, bx(-1.65, H - 3.0, -1.65, 1.65, H - 2.6, 1.65))
            for s in (1, -1):
                with at(0, 0, 0 if s > 0 else PI):
                    put("pane", 0.0, bx(-0.5, 2.0, 1.6, 0.5, H - 4.0, 1.604))
            put("stone", 0.06, bx(-1.9, H + 3.6, -1.9, 1.9, H + 4.2, 1.9))
            put("cyan", 0.03, bx(-1.4, H + 4.2, -1.4, 1.4, H + 4.6, 1.4))
            put("lamp", 0.0, ball(0, H + 5.3, 0, 0.7, 12, 8))
            put("gold", 0.02, cyl(0, H + 4.75, 0, 0.45, 0.3, 10))
            kbox(-1.6, 0, -1.6, 1.6, H + 4.6, 1.6)
    put("stone", 0.1, bx(-half + 1.6, H, -1.4, half - 1.6, H + 3.6, 1.4))
    put("cyan", 0.03, bx(-half - 1.85, H + 3.6, -1.5, half + 1.85, H + 3.95, 1.5))
    kbox(-half + 1.6, H, -1.4, half - 1.6, H + 3.6, 1.4)
    put("stone", 0.06, bx(-5.0, H + 3.95, -1.0, 5.0, H + 5.2, 1.0))
    with at(0, 0, 0, H + 7.0):
        globe(1.6, 0.09)
        put("navy", 0.02, ball(0, 0, 0, 1.56, 14, 10))
        put("gold", 0.02, cyl(0, -1.6, 0, 0.5, 0.8, 10))
        put("dark", 0.0, cyl(0, 1.85, 0, 0.06, 0.5, 6))
    blinker(H + 9.05, 0.4)
    sign("MERIDIAN EXCHANGE", H + 0.6, 1.4, 20.0, 2.2, back=True)


def plaza_a(r=12.0):
    """the plaza round the fountain: paving in rings, a cyan ring at its rim, six benches"""
    for i, (r0, s) in enumerate(((r, "light"), (r - 0.8, "pave2"), (r - 1.6, "light"))):
        put(s, 0.0 if i else 0.04, cyl(0, 0.125 + i * 0.004, 0, r0, 0.25 + i * 0.008, 48, rt=r0 - (0.4 if i == 0 else 0)))
    put("cyan", 0.0, ring(r + 0.1, 0.15, 0.14, 48, 6))
    for i in range(6):
        a = TAU * i / 6 + 0.3
        with at(math.cos(a) * 11.0, math.sin(a) * 11.0, math.atan2(-math.cos(a), -math.sin(a)), 0.25):
            bench_metal()


# =====================================================================================================================
# DRAFT B, "Spire"

POD_R, POD_H = 21.0, 9.0           # the trading floor
SH_R0, SH_R1, SH_TOP, SH_N, SH_TWIST = 13.5, 9.0, 52.0, 12, PI / 4


def tower_b():
    """the round trading floor (the ticker on its parapet), on it the turning tower, the lattice globe; the entrance on +z"""
    put("concrete", 0.08, cyl(0, 0.6, 0, POD_R + 2.0, 1.2, 64))
    kcyl(0, 0, POD_R + 2.0, 0, 1.2)
    y0 = 1.2
    put("stone", 0.08, cyl(0, y0 + 0.4, 0, POD_R, 0.8, 64))
    put("pane", 0.0, cyl(0, y0 + 0.8 + 2.9, 0, POD_R - 0.3, 5.8, 64))
    put("stone", 0.08, cyl(0, y0 + 7.0, 0, POD_R + 0.3, 1.2, 64))
    for i in range(32):                                                         # the trading floor's white fins
        a = TAU * (i + 0.5) / 32
        if abs(math.atan2(math.sin(a), math.cos(a))) < 0.36:
            continue
        with at(math.sin(a) * (POD_R - 0.1), math.cos(a) * (POD_R - 0.1), a):
            put("stone", 0.015, bx(-0.15, y0 + 0.8, -0.2, 0.15, y0 + 6.4, 0.5))
    yp = y0 + POD_H - 1.4
    put("stone", 0.08, cyl(0, yp + 0.3, 0, POD_R + 0.3, 0.6, 64))
    put("stone", 0.06, cyl(0, yp + 1.9, 0, POD_R + 0.2, 2.6, 64))                 # the parapet the ticker runs round
    ticker_drum(POD_R + 0.4, yp + 0.6, 2.6)
    put("cyan", 0.05, sector([(POD_R - 0.6, yp + 3.2), (POD_R + 0.6, yp + 3.2), (POD_R + 0.6, yp + 3.8), (POD_R - 0.6, yp + 3.8)], 0, TAU, 64))
    put("light", 0.0, cyl(0, yp + 3.3, 0, POD_R - 0.55, 0.4, 64))                 # the roof, a terrace round the tower
    put("gold", 0.0, sector([(POD_R + 0.6, yp + 3.32), (POD_R + 0.605, yp + 3.32), (POD_R + 0.605, yp + 3.44), (POD_R + 0.6, yp + 3.44)], 0, TAU, 64))
    kcyl(0, 0, POD_R, 0, yp + 3.8)
    # the tower: floors taper and turn as they rise
    yb = yp + 3.8
    fh = (SH_TOP - yb) / SH_N
    lv = lambda i: (SH_R0 + (SH_R1 - SH_R0) * i / SH_N, SH_TWIST * i / SH_N, yb + fh * i)
    for i in range(SH_N):
        r0, a0, ya = lv(i)
        r1, a1, yb_ = lv(i + 1)
        put("stone", 0.06, frustum(octo(r0 + 0.5, a0), octo(r0 + 0.5, a0), ya, ya + 0.7))
        put("pane", 0.0, frustum(octo(r0 - 0.3, a0), octo(r1 - 0.3, a1), ya + 0.7, yb_))
        kcyl(0, 0, (r0 + r1) / 2 * 0.93, ya, yb_)
    rT, aT, yT = lv(SH_N)
    put("stone", 0.08, frustum(octo(rT + 0.7, aT), octo(rT + 0.7, aT), yT, yT + 1.0))
    band(octo(rT + 0.7, aT), octo(rT + 0.7, aT), yT + 0.55, yT + 1.0, "cyan", t=0.02)
    for k in range(8):                                                          # the columns, following the turn
        pts = []
        for i in range(SH_N + 1):
            r, a, y = lv(i)
            c = octo(r + 0.15, a)[k]
            pts.append((c[0], y, c[1]))
        pts.append((pts[-1][0], yT + 0.9, pts[-1][2]))
        put("stone", 0.04, path_tube(pts, 0.42, 6))
    # the globe on a mast: gilt meridians round a lit core, a red lamp over it
    yg = yT + 1.3 + 7.5
    put("dark", 0.03, cyl(0, (yT + 1.3 + yg) / 2, 0, 0.5, yg - yT - 1.3, 8, rt=0.35))
    put("dark", 0.02, cyl(0, yg + 3.3, 0, 0.3, 6.6, 8, rt=0.2))                   # the axle the globe turns on, pole to pole
    put("stone", 0.04, cyl(0, yT + 1.8, 0, 2.6, 1.0, 16, rt=1.6))
    with turning("spin"):
        with at(0, 0, 0, yg):
            globe(6.0, 0.18)
    put("cyan_lit", 0.0, ball(0, yg, 0, 1.4, 14, 10))
    put("dark", 0.0, cyl(0, yg + 7.8, 0, 0.12, 2.4, 6))
    blinker(yg + 9.2, 0.6)
    kcyl(0, 0, 2.6, yT, yT + 2.3)
    entrance_b()


def entrance_b():
    """the doors: a glazed bay cut into the trading floor's front, a cantilevered glass canopy on raked struts with the name
    on its edge, steps and a landing"""
    z0 = POD_R - 1.5
    put("stone", 0.06, bx(-8.0, 1.2, z0 - 1.0, 8.0, 7.4, z0 + 2.4))
    put("pane", 0.0, bx(-7.2, 1.2, z0 + 2.4, 7.2, 6.6, z0 + 2.41))
    for i in range(7):
        put("stone", 0.0, bx(-7.25 + i * 2.4, 1.2, z0 + 2.41, -7.05 + i * 2.4, 6.6, z0 + 2.5))
    put("dark", 0.0, bx(-2.4, 1.2, z0 + 2.41, 2.4, 4.4, z0 + 2.42))
    for i in range(2):
        put("pane", 0.0, bx(-2.25 + i * 2.35, 1.2, z0 + 2.42, -0.05 + i * 2.35, 4.25, z0 + 2.43))
    kbox(-8.0, 0, z0 - 1.0, 8.0, 7.4, z0 + 2.4)
    # the canopy: a white edge beam round a glass roof, hung on rods from the parapet, two raked struts under its front
    zc0, zc1, yc = z0 + 2.4, z0 + 9.5, 7.4
    put("stone", 0.05, bx(-10.5, yc, zc1 - 0.6, 10.5, yc + 0.9, zc1))
    for sx in (-1, 1):
        put("stone", 0.04, bx(sx * 10.5 - 0.3, yc, zc0, sx * 10.5 + 0.3, yc + 0.6, zc1 - 0.6))
        put("dark", 0.0, strut((sx * 9.0, 12.3, math.sqrt((POD_R + 0.6) ** 2 - 81.0) - 0.1), (sx * 9.0, yc + 0.9, zc1 - 0.3), 0.06, 4))
    for i in range(1, 7):
        put("stone", 0.0, bx(-10.2, yc + 0.2, zc0 + i * 1.0 - 0.06, 10.2, yc + 0.5, zc0 + i * 1.0 + 0.06))
    put("pane", 0.0, bx(-10.2, yc + 0.5, zc0, 10.2, yc + 0.52, zc1 - 0.6))
    put("cyan", 0.0, bx(-10.5, yc - 0.12, zc1 - 0.6, 10.5, yc, zc1))
    kbox(-10.5, yc, zc0, 10.5, yc + 0.9, zc1)
    sign("MERIDIAN EXCHANGE", yc + 0.02, zc1, 14.0, 0.86)
    for sx in (-1, 1):
        put("steel", 0.03, strut((sx * 6.0, 1.2, zc0 + 2.0), (sx * 8.5, yc, zc1 - 0.8), 0.18, 8))
        put("concrete", 0.02, bx(sx * 6.0 - 0.4, 1.2, zc0 + 1.6, sx * 6.0 + 0.4, 1.3, zc0 + 2.4))
    # the landing in front, and steps down to the forecourt
    put("concrete", 0.05, bx(-10.0, 0, POD_R + 1.6, 10.0, 1.2, zc0 + 2.6))
    kbox(-10.0, 0, POD_R + 1.6, 10.0, 1.2, zc0 + 2.6)
    steps(-9.5, 9.5, zc0 + 2.6, 0.8, 2)
    for sx in (-1, 1):
        with at(sx * 14.0, POD_R + 3.0, 0 if sx > 0 else PI):
            banner_pole(13.0, b=True)


def vault(span, L, rise, y0, ribs, glass="pane", rib="stone", n=14, ends=(True, True)):
    """a glazed barrel vault spanning `span` across z, L long along x, rising `rise` from y0: glass between white arched
    ribs, purlins along it, its ends glazed (ends: the -x and +x ends); returns the arc's points [(z, y)], its radius and
    centre height"""
    R = (span * span / 4 + rise * rise) / (2 * rise)
    yc = y0 + rise - R
    h = math.asin(span / 2 / R)
    arc = [(R * math.sin(-h + 2 * h * i / n), yc + R * math.cos(-h + 2 * h * i / n)) for i in range(n + 1)]
    shell = [(z, y) for z, y in arc] + [(z, y - 0.12) for z, y in reversed(arc)]
    put(glass, 0.0, extrude(shell, L, "x"))
    for x in ribs:
        put(rib, 0.05, path_tube([(x, y + 0.12, z) for z, y in arc], 0.22, 6))
    for k in (3, 7, 11):
        z, y = arc[k]
        put(rib, 0.0, path_tube([(-L / 2, y + 0.1, z), (L / 2, y + 0.1, z)], 0.1, 4))
    for e, sx in zip(ends, (-1, 1)):
        if e:
            put(glass, 0.0, xf(extrude(arc, 0.04, "x"), (sx * (L / 2 - 0.3), 0, 0)))
    return arc, R, yc


def hall_b(L=56.0, D=24.0, name="TRADE HALL"):
    """the trade hall, L along x, D deep: low white walls with a glazed band, a glass barrel vault on white arches along x,
    a smaller vault crossing it out to the front for the door, glazed fan ends; three loading doors at the back"""
    P, Hw = 0.6, 5.0
    zf = D / 2 - 4.0                                  # the main hall's front wall; the door's vault runs on out to D/2
    put("concrete", 0.08, bx(-L / 2 - 0.6, 0, -D / 2 - 0.6, L / 2 + 0.6, P, D / 2 + 0.6))
    for z0, z1 in ((-D / 2, -D / 2 + 0.6), (zf - 0.6, zf)):
        put("stone", 0.1, bx(-L / 2, P, z0, L / 2, P + Hw, z1))
        kbox(-L / 2, 0, z0, L / 2, P + Hw, z1)
    for sx in (-1, 1):
        put("stone", 0.1, bx(sx * L / 2 - 0.3, P, -D / 2, sx * L / 2 + 0.3, P + Hw, zf))
        kbox(sx * L / 2 - 0.3, 0, -D / 2, sx * L / 2 + 0.3, P + Hw, zf)
    put("pane", 0.0, bx(-L / 2 + 0.6, P + 1.6, zf, L / 2 - 0.6, P + 3.8, zf + 0.006))
    band(rect(-L / 2 - 0.3, -D / 2, L / 2 + 0.3, zf), rect(-L / 2 - 0.3, -D / 2, L / 2 + 0.3, zf), P + Hw - 0.5, P + Hw, "cyan", t=0.03)
    span = zf + D / 2
    with at(0, (zf - D / 2) / 2):
        arc, R, yc = vault(span, L + 0.6, 6.5, P + Hw, [-L / 2 + 0.3 + i * L / 14 for i in range(15)])
        with at(0, 0, PI / 2):                                                      # (kprofile's section is across x)
            kprofile([(-z, y) for z, y in arc[::2]], -L / 2, L / 2, 0.6)
        put("stone", 0.04, path_tube([(-L / 2 - 0.3, arc[7][1] + 0.35, arc[7][0]), (L / 2 + 0.3, arc[7][1] + 0.35, arc[7][0])], 0.3, 6))
        for sx in (-1, 1):                                                          # the fan ends
            with at(sx * (L / 2 + 0.3), 0):
                for k in range(1, 7):
                    z = -span / 2 + span * k / 7
                    yt = yc + math.sqrt(R * R - z * z)
                    put("stone", 0.0, bx(-0.1, P + Hw, z - 0.09, 0.1, yt, z + 0.09))
    # the door: a cross vault out to the front
    Lc = D / 2 - zf + 3.0                                # (its back end tucked under the main vault)
    with at(0, D / 2 - 0.3 - Lc / 2, PI / 2):                     # (its x along -z: its -x end is the front)
        vault(12.0, Lc, 4.2, P + Hw - 1.0, [-Lc / 2 + 0.3, Lc / 2 - 0.3], ends=(True, False))
    put("pane", 0.0, bx(-5.5, P, D / 2 - 0.62, 5.5, P + Hw - 1.4, D / 2 - 0.6))
    for sx in (-1, 1):
        put("stone", 0.08, bx(sx * 6.0 - 0.5, P, zf, sx * 6.0 + 0.5, P + Hw - 1.0, D / 2))
        kbox(sx * 6.0 - 0.5, 0, zf, sx * 6.0 + 0.5, P + Hw - 1.0, D / 2)
    put("stone", 0.06, bx(-6.5, P + Hw - 1.4, D / 2 - 0.6, 6.5, P + Hw - 0.6, D / 2))
    sign(name, P + Hw - 0.6 + 0.3, D / 2 - 0.3, 8.5, 1.0)
    for x in (-3.2, 0.0, 3.2):
        put("dark", 0.02, bx(x - 1.4, P, D / 2 - 0.5, x + 1.4, P + 3.6, D / 2 - 0.4))
        put("pane", 0.0, bx(x - 1.25, P, D / 2 - 0.4, x + 1.25, P + 3.45, D / 2 - 0.39))
    back_docks(L, D, P, Hw)


def gate_b(half=14.5):
    """one great ring standing across the avenue, a meridian: its feet in footings either side, the name hung across it
    on two arms, a red lamp at its crown"""
    R = 17.0
    yc = math.sqrt(R * R - half * half)
    a0 = math.atan2(-yc, half)                                     # the ring's foot (angle in the x-y plane)
    prof = [(R - 0.9, -0.7), (R + 0.7, -0.7), (R + 0.7, 0.7), (R - 0.9, 0.7)]
    up = (-PI / 2, 0, 0)                                           # (a sector's angle t lands at (R cos t, R sin t) in x-y)
    put("stone", 0.12, xf(sector(prof, a0, PI - a0, 40), (0, yc, 0), up))
    put("cyan_lit", 0.0, xf(sector([(R - 0.93, -0.25), (R - 0.9, -0.25), (R - 0.9, 0.25), (R - 0.93, 0.25)], a0 + 0.04, PI - a0 - 0.04, 40), (0, yc, 0), up))
    for s in (-1, 1):
        put("gold", 0.0, xf(sector([(R + 0.1, s * 0.7), (R + 0.35, s * 0.7), (R + 0.35, s * 0.705), (R + 0.1, s * 0.705)], a0 + 0.06, PI - a0 - 0.06, 40), (0, yc, 0), up))
    for sx in (-1, 1):
        put("concrete", 0.05, bx(sx * half - 2.6, 0, -2.0, sx * half + 2.6, 1.0, 2.0))
        put("cyan", 0.02, bx(sx * half - 2.65, 0.7, -2.05, sx * half + 2.65, 0.9, 2.05))
    for i in range(9):                                               # its collider: boxes round the arc
        t0 = a0 + (PI - 2 * a0) * i / 9
        t1 = a0 + (PI - 2 * a0) * (i + 1) / 9
        (x0, y0), (x1, y1) = (R * math.cos(t0), yc + R * math.sin(t0)), (R * math.cos(t1), yc + R * math.sin(t1))
        kbox(min(x0, x1) - 0.4, max(0, min(y0, y1) - 0.6), -0.7, max(x0, x1) + 0.4, max(y0, y1) + 0.6, 0.7)
    yb = 11.6
    xr = math.sqrt((R - 0.9) ** 2 - (yb + 1.1 - yc) ** 2)
    put("navy", 0.06, bx(-13.0, yb, -0.5, 13.0, yb + 2.2, 0.5))
    put("cyan", 0.0, bx(-13.0, yb - 0.1, -0.51, 13.0, yb, 0.51))
    for sx in (-1, 1):
        put("dark", 0.03, bx(sx * 12.9, yb + 0.7, -0.25, sx * (xr + 0.2), yb + 1.5, 0.25))
    kbox(-13.0, yb, -0.5, 13.0, yb + 2.2, 0.5)
    sign("MERIDIAN EXCHANGE", yb + 0.1, 0.5, 20.0, 2.0, back=True)
    blinker(yc + R + 0.9, 0.4)


def plaza_b(r=12.0):
    """the plaza round the fountain: pale paving, gilt meridian lines out from the basin, a navy rim, curved benches"""
    put("light", 0.04, cyl(0, 0.125, 0, r, 0.25, 48, rt=r - 0.3))
    put("navy", 0.0, sector([(r - 0.3, 0.25), (r, 0.25), (r, 0.256), (r - 0.3, 0.256)], 0, TAU, 48))
    for i in range(16):
        a = TAU * i / 16
        with at(0, 0, a):
            put("gold", 0.0, bx(-0.08, 0.25, 9.9, 0.08, 0.256, r - 0.4))
    for i in range(4):
        a = TAU * i / 4 + PI / 4
        put("alu", 0.02, sector([(10.6, 0.25), (11.2, 0.25), (11.2, 0.7), (10.6, 0.7)], a - 0.22, a + 0.22, 8))
        put("navy", 0.0, sector([(10.6, 0.7), (11.2, 0.7), (11.2, 0.78), (10.6, 0.78)], a - 0.22, a + 0.22, 8))
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        put("alu", 0.01, cyl(math.cos(a) * (r - 0.9), 0.25 + 0.45, math.sin(a) * (r - 0.9), 0.18, 0.9, 8))
        put("lamp", 0.0, cyl(math.cos(a) * (r - 0.9), 0.25 + 0.95, math.sin(a) * (r - 0.9), 0.2, 0.1, 8))


# =====================================================================================================================
# THE MARKET AND THE PORT (both drafts; the layouts of docs/meridian-proposals/layouts.md): shop terraces with an arcade,
# kiosks with a small ticker, quote boards, market stalls (kepler_kit's), warehouses, the plaza round the tower, streets.

MER_HEX2 = {
    # the traders' own colours, one per shop: on its awning or canopy fascia and its board's lettering
    "shopc": 0xFF6B6B, "shopm": 0x5FD3A0, "shopv": 0xA98BFF, "shopo": 0xFF9F1C,
    "road": 0x55516A,      # the streets in the drafts (in the game the traffic's own road surface)
}
HEX.update(MER_HEX2)
SLOT_COLORS.update({k: S(v) for k, v in MER_HEX2.items()})
SHOP_ACC = ["cyan", "shopc", "gold", "shopm", "shopv", "shopo"]
UNIT_W, UNIT_D, ARCADE = 9.0, 12.0, 3.0


def unit(acc, w=UNIT_W, d=UNIT_D, left_post=True, right_post=True):
    """a shop unit of a terrace, w wide, d deep behind its front (z 0): two storeys, a lit glazed shopfront and its door
    under the arcade's canopy (ARCADE out, on posts), the trader's board over the door, an office floor with a window
    band, a parapet with a cyan line"""
    H1, H2 = 4.6, 8.2
    put("cream", 0.07, bx(-w / 2, 0, -d, w / 2, H2, 0))
    put("stone", 0.04, bx(-w / 2 - 0.05, H2, -d - 0.05, w / 2 + 0.05, H2 + 0.6, 0.05))
    put("cyan", 0.0, bx(-w / 2 - 0.05, H2 + 0.22, 0.05, w / 2 + 0.05, H2 + 0.38, 0.055))
    kbox(-w / 2, 0, -d, w / 2, H2 + 0.6, 0)
    put("shop", 0.0, bx(-w / 2 + 0.6, 0.3, -0.01, w / 2 - 0.6, H1 - 1.0, 0.005))
    for k in range(4):
        x = -w / 2 + 0.6 + (w - 1.2) * k / 3
        put("alu", 0.0, bx(x - 0.07, 0.3, 0.0, x + 0.07, H1 - 1.0, 0.06))
    put("dark", 0.0, bx(-0.75, 0.0, 0.0, 0.75, 2.6, 0.07))
    put("pane", 0.0, bx(-0.6, 0.05, 0.07, 0.6, 2.5, 0.075))
    put("board", 0.02, bx(-w / 2 + 0.9, H1 - 0.9, 0.0, w / 2 - 0.9, H1 - 0.15, 0.1))
    for i in range(7):
        x0 = -w / 2 + 1.3 + i * (w - 2.6) / 7
        put(acc, 0.0, bx(x0, H1 - 0.68, 0.1, x0 + (w - 2.6) / 7 * 0.7, H1 - 0.37, 0.105))
    put("pane", 0.0, bx(-w / 2 + 0.5, H1 + 0.7, -0.01, w / 2 - 0.5, H2 - 0.8, 0.005))
    for k in range(1, 4):
        x = -w / 2 + w * k / 4
        put("stone", 0.0, bx(x - 0.12, H1 + 0.7, 0.0, x + 0.12, H2 - 0.8, 0.18))
    # the arcade: a canopy slab on posts, the trader's colour on its fascia, a lamp under it
    put("stone", 0.04, bx(-w / 2, H1, 0, w / 2, H1 + 0.35, ARCADE))
    put(acc, 0.0, bx(-w / 2, H1, ARCADE, w / 2, H1 + 0.35, ARCADE + 0.006))
    kbox(-w / 2, H1, 0, w / 2, H1 + 0.35, ARCADE)
    for sx, on in ((-1, left_post), (1, right_post)):
        if on:
            put("alu", 0.02, cyl(sx * (w / 2 - 0.25), H1 / 2, ARCADE - 0.3, 0.14, H1, 8))
            kcyl(sx * (w / 2 - 0.25), ARCADE - 0.3, 0.14, 0, H1)
    put("lamp", 0.0, bx(-1.2, H1 - 0.06, 1.2, 1.2, H1, 1.8))
    put("pave2", 0.0, bx(-w / 2, 0, 0, w / 2, 0.1, ARCADE))                         # the arcade's floor
    put("alu", 0.03, bx(w / 2 - 2.6, H2 + 0.6, -d + 1.5, w / 2 - 1.0, H2 + 1.6, -d + 3.5))   # a roof unit


def terrace(n, seed=0, gap_every=0, gap=4.0):
    """n units side by side along x, centred, fronts at z 0 (a passage `gap` wide after every `gap_every` units); returns
    its length"""
    xs, x = [], 0.0
    for i in range(n):
        xs.append(x)
        x += UNIT_W + (gap if gap_every and (i + 1) % gap_every == 0 and i < n - 1 else 0.0)
    L = xs[-1] + UNIT_W
    for i, x0 in enumerate(xs):
        joined_l = i > 0 and abs(xs[i - 1] + UNIT_W - x0) < 0.01
        with at(x0 - L / 2 + UNIT_W / 2, 0):
            unit(SHOP_ACC[(i + seed) % len(SHOP_ACC)], left_post=not joined_l)
    return L


def crescent(r, a0, a1, seed=0, per=3, gap=4.0):
    """shop units round an arc, their fronts on radius r facing its middle, from angle a0 to a1 (radians, x = cos, z = sin),
    a passage `gap` wide after every `per`; the run centred in the arc. Returns [(angle, half-width)] of each group"""
    step, gstep = UNIT_W / r, gap / r
    sizes, used = [], -gstep
    while True:                                                     # whole groups while they fit, then a shorter one
        k = per
        while k and used + gstep + k * step > (a1 - a0) + 1e-6:
            k -= 1
        if not k:
            break
        sizes.append(k)
        used += gstep + k * step
        if k < per:
            break
    a, groups, i = a0 + ((a1 - a0) - used) / 2, [], 0
    for k in sizes:
        g0 = a
        for _ in range(k):
            th = a + step / 2
            with at(math.cos(th) * r, math.sin(th) * r, face_frame(th + PI)):
                unit(SHOP_ACC[(i + seed) % len(SHOP_ACC)])
            a += step
            i += 1
        groups.append(((g0 + a) / 2, (a - g0) / 2))
        a += gstep
    return groups


def kiosk(acc):
    """a round kiosk: glazed counter, a small ticker under a conical canopy in the trader's colour"""
    put("concrete", 0.02, cyl(0, 0.1, 0, 2.6, 0.2, 16))
    put("stone", 0.05, cyl(0, 1.6, 0, 1.9, 2.8, 16))
    put("shop", 0.0, sector([(1.9, 0.9), (1.905, 0.9), (1.905, 2.1), (1.9, 2.1)], 0.6, TAU - 0.6, 14))
    ticker_drum(1.95, 2.4, 0.6, seg=24)
    put(acc, 0.04, cyl(0, 3.3, 0, 3.0, 0.5, 16, rt=1.4))
    put("gold", 0.01, ball(0, 3.75, 0, 0.3, 8, 6))
    kcyl(0, 0, 1.9, 0, 3.0)


def quote_board(w=9.0, h=10.0):
    """the day's quotes on two posts, both faces (canvas in the game: a `quotes` mark); here navy with lit rows"""
    for sx in (-1, 1):
        put("concrete", 0.02, bx(sx * w * 0.35 - 0.5, 0, -0.5, sx * w * 0.35 + 0.5, 0.4, 0.5))
        put("steel", 0.03, bx(sx * w * 0.35 - 0.2, 0.4, -0.2, sx * w * 0.35 + 0.2, h - 4.2, 0.2))
        kbox(sx * w * 0.35 - 0.2, 0, -0.2, sx * w * 0.35 + 0.2, h - 4.2, 0.2)
    put("navy", 0.05, bx(-w / 2, h - 4.2, -0.3, w / 2, h, 0.3))
    put("cyan", 0.02, bx(-w / 2 - 0.1, h, -0.35, w / 2 + 0.1, h + 0.3, 0.35))
    kbox(-w / 2, h - 4.2, -0.3, w / 2, h + 0.3, 0.3)
    if BUILD[0]:
        mark("quotes", h - 4.2, w=w, h=4.2)
        return
    for s in (1, -1):
        for row in range(4):
            y = h - 3.7 + row * 0.85
            for c in range(6):
                x0 = -w / 2 + 0.5 + c * (w - 1.0) / 6
                put("ticker" if (row + c) % 3 else "cyan_lit", 0.0, bx(x0, y, s * 0.3, x0 + (w - 1.0) / 6 * 0.8, y + 0.5, s * 0.305))


def warehouse_m(w=24.0, d=16.0, h=8.0, trim="cyan", lit=False):
    """a warehouse, w along x, d deep, doors toward +z: panelled walls, a north-light roof (teeth across x, glazed on
    their upright faces), two striped roll-up doors (lit: one open on a lit inside, a wholesale hall), a dock"""
    put("light", 0.12, bx(-w / 2, 0, -d / 2, w / 2, h, d / 2))
    kbox(-w / 2, 0, -d / 2, w / 2, h, d / 2)
    for i in range(1, 8):
        x = -w / 2 + w * i / 8
        for z in (-d / 2 - 0.005, d / 2):
            put("panel", 0.0, bx(x - 0.15, 0, z, x + 0.15, h, z + 0.005))
    band(rect(-w / 2, -d / 2, w / 2, d / 2), rect(-w / 2, -d / 2, w / 2, d / 2), h - 1.0, h - 0.6, trim, t=0.01)
    teeth = max(3, round(w / 6))
    tw, rise = w / teeth, 2.4
    for i in range(teeth):
        x0 = -w / 2 + i * tw
        put("roof", 0.06, xf(extrude([(x0, 0.0), (x0 + tw, rise), (x0 + tw, 0.0)], d, "z"), (0, h, 0)))
        put("pane", 0.0, bx(x0 + tw - 0.004, h + 0.3, -d / 2 + 0.8, x0 + tw + 0.01, h + rise - 0.3, d / 2 - 0.8))
    kbox(-w / 2, h, -d / 2, w / 2, h + rise, d / 2)
    for i, s in enumerate((-1, 1)):
        x = s * w * 0.22
        if lit and i == 0:
            put("shop", 0.0, bx(x - w * 0.14, 0, d / 2 - 0.01, x + w * 0.14, h * 0.62, d / 2 + 0.005))
        else:
            put("panel", 0.03, bx(x - w * 0.14, 0, d / 2 - 0.1, x + w * 0.14, h * 0.62, d / 2 + 0.15))
            for j in range(1, 6):
                put("dark", 0.0, bx(x - w * 0.14, h * 0.62 * j / 6, d / 2 + 0.15, x + w * 0.14, h * 0.62 * j / 6 + 0.1, d / 2 + 0.155))
        put("hazard", 0.0, bx(x - w * 0.15, h * 0.62, d / 2, x + w * 0.15, h * 0.62 + 0.35, d / 2 + 0.2))
        put("dark", 0.02, bx(x - 0.4, h * 0.62 + 0.6, d / 2, x + 0.4, h * 0.62 + 1.0, d / 2 + 0.4))
        put("lamp", 0.0, bx(x - 0.32, h * 0.62 + 0.55, d / 2 + 0.05, x + 0.32, h * 0.62 + 0.6, d / 2 + 0.35))
    put("concrete", 0.04, bx(-w * 0.43, 0, d / 2, w * 0.43, 1.1, d / 2 + 3.0))
    kbox(-w * 0.43, 0, d / 2, w * 0.43, 1.1, d / 2 + 3.0)
    for i in range(-4, 5):
        put("hazard" if i % 2 else "dark", 0.0, bx(i * 1.6 - 0.4, 1.1, d / 2 + 2.9, i * 1.6 + 0.4, 1.105, d / 2 + 3.0))


def plaza_round(r_in, r_out):
    """the plaza round the tower: paving from r_in to r_out, rings of a lighter stone every 8 m, gilt meridian lines out
    from the tower, a cyan rim (flat: paint on the ground)"""
    put("pave2", 0.0, sector([(r_in, 0.0), (r_out, 0.0), (r_out, 0.06), (r_in, 0.06)], 0, TAU, 72))
    r = r_in + 6.0
    while r < r_out - 2.0:
        put("light", 0.0, sector([(r, 0.06), (r + 1.2, 0.06), (r + 1.2, 0.065), (r, 0.065)], 0, TAU, 72))
        r += 8.0
    for i in range(24):
        with at(0, 0, TAU * i / 24):
            put("gold", 0.0, bx(-0.1, 0.06, r_in + 1.0, 0.1, 0.066, r_out - 1.0))
    put("cyan", 0.0, sector([(r_out - 0.6, 0.06), (r_out, 0.06), (r_out, 0.068), (r_out - 0.6, 0.068)], 0, TAU, 72))


def plaza_square(h, c, r_in):
    """the plaza round the tower: a square of paving 2h across with its corners cut by c, rings of a lighter stone round
    the tower, gilt lines out along the diagonals and the axes, a cyan rim"""
    pts = [(h, -h + c), (h, h - c), (h - c, h), (-h + c, h), (-h, h - c), (-h, -h + c), (-h + c, -h), (h - c, -h)]
    put("pave2", 0.0, frustum(pts, pts, 0.0, 0.06))
    for r in (r_in + 5.0, r_in + 13.0):
        put("light", 0.0, sector([(r, 0.06), (r + 1.2, 0.06), (r + 1.2, 0.065), (r, 0.065)], 0, TAU, 64))
    for i in range(8):
        with at(0, 0, TAU * i / 8):
            put("gold", 0.0, bx(-0.1, 0.06, r_in + 1.0, 0.1, 0.066, (h - 1.0) if i % 2 == 0 else (2 * h - c) / math.sqrt(2) - 1.0))
    band(pts, pts, 0.0, 0.07, "cyan", t=0.3)


def street(L, w=14.0, z0=0.0):
    """a street from z0 out to z0 + L along +z, w wide (in the game the traffic's own road surface, loc.paved), with a
    dashed centre line; flat"""
    put("road", 0.0, bx(-w / 2, 0.0, z0, w / 2, 0.05, z0 + L))
    z = z0 + 2.0
    while z < z0 + L - 3.0:
        put("light", 0.0, bx(-0.12, 0.05, z, 0.12, 0.055, z + 3.0))
        z += 7.0


# =====================================================================================================================
# THE HUB (docs/meridian-proposals/hub.md): the new centrepiece in two drafts, each with doors on four sides and the live
# ticker wrapped round it, and the pieces of the site round it that aren't the game's already (the yard's slab and rails,
# ported from settlements.js; the motor pool's fence, gate and gatehouse). Today's look is kept for everything but the
# centrepiece: cream walls with pale glass bands, cyan cornices and trim, navy boards, gold lines.

MER_HEX3 = {
    "yardslab": 0x6B6880,  # the container yard's slab (today's)
    "apron": 0x7A7690,     # the motor pool's apron
}
HEX.update(MER_HEX3)
SLOT_COLORS.update({k: S(v) for k, v in MER_HEX3.items()})


def _round_tier(R, y0, y1, tick_h, bands, fins, speed, skip=()):
    """a round tier of radius R from y0 to y1: cream wall, glass bands, pilasters (`fins` round it, none at the angles in
    skip), and under its top cornice the ticker between two cyan cornices. Returns the ticker's foot"""
    put("cream", 0.14, cyl(0, (y0 + y1) / 2, 0, R, y1 - y0, 64))
    kcyl(0, 0, R, y0, y1)
    yc1 = y1 - 0.6                                  # the top cornice
    yt = yc1 - 0.2 - tick_h                         # the ticker's foot
    yc0 = yt - 0.2 - 0.6                            # the cornice under it
    for b0, b1 in bands:
        put("pane", 0.0, sector([(R - 0.01, b0), (R + 0.004, b0), (R + 0.004, b1), (R - 0.01, b1)], 0, TAU, 64))
    for i in range(fins):
        a = TAU * (i + 0.5) / fins
        if any(abs((a - s + PI) % TAU - PI) < 0.2 for s in skip):
            continue
        with at(0, 0, a):
            put("cream", 0.015, bx(-0.24, y0 + 0.2, R - 0.05, 0.24, yc0, R + 0.4))
    for ya, yb in ((yc0, yc0 + 0.6), (yc1, y1 + 0.15)):                   # (rings: the roof inside stays the tier's)
        put("cyan", 0.06, sector([(R - 0.3, ya), (R + 0.7, ya), (R + 0.7, yb), (R - 0.3, yb)], 0, TAU, 64))
        put("gold", 0.0, sector([(R + 0.7, ya + 0.22), (R + 0.705, ya + 0.22), (R + 0.705, ya + 0.36), (R + 0.7, ya + 0.36)], 0, TAU, 64))
    kcyl(0, 0, R + 0.7, yc0, y1)
    ticker_drum(R + 0.35, yt, tick_h, speed=speed)
    return yt


def door_a(R, y0):
    """a door of the Rotunda's trading floor on its +z side (the wall at radius R, the floor at y0): a gold frame, four
    glass leaves, a lit transom, a cyan canopy cantilevered from the wall (its back in it) with the name on its fascia"""
    z = math.sqrt(R * R - 4.6 ** 2)                 # (the frame's back corners stay in the wall)
    put("gold", 0.03, bx(-4.6, y0, z - 0.4, 4.6, y0 + 7.6, R + 0.3))
    put("dark", 0.0, bx(-4.2, y0, R + 0.3, 4.2, y0 + 7.2, R + 0.31))
    for i in range(4):
        put("pane", 0.0, bx(-4.0 + i * 2.05, y0 + 0.1, R + 0.31, -2.15 + i * 2.05, y0 + 5.6, R + 0.32))
    put("lamp", 0.0, bx(-4.0, y0 + 5.9, R + 0.31, 4.0, y0 + 6.9, R + 0.32))
    yc = y0 + 7.8
    put("cyan", 0.05, bx(-6.0, yc, math.sqrt(R * R - 36.0) - 0.3, 6.0, yc + 0.9, R + 4.5))
    put("gold", 0.0, bx(-6.0, yc + 0.9, R + 4.3, 6.0, yc + 0.905, R + 4.5))
    kbox(-6.0, yc, R, 6.0, yc + 0.9, R + 4.5)
    sign("MERIDIAN EXCHANGE", yc + 0.02, R + 4.5, 10.0, 0.86)


def centre_a():
    """A, "Rotunda": a round trading floor glazed between pilasters, a door on each side under a canopy, and two drums
    stepping in above it, each of the three with the ticker under its cornice (the middle one running the other way); a
    glazed lantern, a cyan dome with gold ribs, the gilt globe turning on the spire, the red lamp. Doors at +-x and +-z"""
    R0, P = 22.0, 1.2
    put("concrete", 0.1, cyl(0, P / 2, 0, R0 + 1.5, P, 64))
    for i, h in enumerate((0.8, 0.4)):                                              # steps all round
        put("stone2", 0.04, cyl(0, h / 2, 0, R0 + 1.5 + 0.9 * (i + 1), h, 64))
        kcyl(0, 0, R0 + 1.5 + 0.9 * (i + 1), 0, h)
    kcyl(0, 0, R0 + 1.5, 0, P)
    doors = [0.0, PI / 2, PI, 3 * PI / 2]
    tiers = [(R0, P, 14.8, 3.0, [(P + 0.6, 9.4)], 40, 0.014),
             (17.0, 14.8, 27.4, 2.4, [(16.2, 18.6), (19.8, 22.2)], 28, -0.018),
             (12.5, 27.4, 38.4, 2.0, [(28.8, 31.0), (32.2, 34.4)], 20, 0.022)]
    for i, (R, y0, y1, th, bands, fins, sp) in enumerate(tiers):
        _round_tier(R, y0, y1, th, bands, fins, sp, skip=doors if i == 0 else ())
    for d in doors:
        with at(0, 0, d):
            door_a(R0, P)
    # the top: a lantern of glass between cream ribs, a cyan dome with gold ribs, the globe turning on the spire
    yt = 38.4
    put("stone2", 0.05, cyl(0, yt + 0.3, 0, 9.6, 0.6, 32))
    put("pane", 0.0, cyl(0, yt + 2.6, 0, 8.0, 4.0, 32))
    for i in range(12):
        a = TAU * i / 12
        put("cream", 0.02, bx(math.sin(a) * 8.0 - 0.3, yt + 0.6, math.cos(a) * 8.0 - 0.3, math.sin(a) * 8.0 + 0.3, yt + 4.6, math.cos(a) * 8.0 + 0.3))
    put("cyan", 0.05, cyl(0, yt + 4.9, 0, 9.2, 0.6, 32))
    put("gold", 0.0, sector([(9.2, yt + 5.05), (9.205, yt + 5.05), (9.205, yt + 5.17), (9.2, yt + 5.17)], 0, TAU, 32))
    yd, rd, hd = yt + 5.2, 8.8, 6.2
    prof = [(rd * math.cos(PI / 2 * k / 10), yd + hd * math.sin(PI / 2 * k / 10)) for k in range(10)] + [(0.0, yd + hd)]
    put("cyan", 0.08, lathe(prof, 32))
    for i in range(8):
        a = TAU * i / 8
        rib = [(math.sin(a) * (r + 0.05), y + 0.05, math.cos(a) * (r + 0.05)) for r, y in prof[:-1]] + [(0.0, yd + hd + 0.05, 0.0)]
        put("gold", 0.0, path_tube(rib, 0.12, 5))
    kcyl(0, 0, 9.6, yt, yd)
    kcyl(0, 0, rd * 0.8, yd, yd + hd * 0.7)
    ytop = yd + hd                                                                  # 49.8
    put("gold", 0.02, cyl(0, ytop + 4.2, 0, 0.16, 8.4, 8, rt=0.08))                # the axle and spire
    put("gold", 0.02, cyl(0, ytop + 0.35, 0, 0.6, 0.7, 12, rt=0.35))
    with at(0, 0, 0, ytop + 2.8):
        with turning("spin"):
            globe(2.0, 0.09)
    blinker(ytop + 8.8, 0.5)


def door_b(R, y0, yr):
    """a door of the Halo's trading floor on its +z side (glass at radius R, the floor at y0, the roof's underside at yr):
    a gold frame, two pairs of glass leaves, a lit transom"""
    z = math.sqrt(R * R - 4.4 ** 2)
    put("gold", 0.03, bx(-4.4, y0, z - 0.3, 4.4, yr, R + 0.3))
    put("dark", 0.0, bx(-4.0, y0, R + 0.3, 4.0, yr - 0.4, R + 0.31))
    for i in range(4):
        put("pane", 0.0, bx(-3.85 + i * 1.95, y0 + 0.1, R + 0.31, -2.05 + i * 1.95, y0 + 4.6, R + 0.32))
    put("lamp", 0.0, bx(-3.85, y0 + 4.9, R + 0.31, 3.85, yr - 0.6, R + 0.32))


HALO_R = 29.65                       # the Halo's ticker
TWR = (9.5, 3.0)                     # the Halo's tower: half its side, the chamfer on its corners


def tower_plan(S, c):
    return [(S, -S + c), (S, S - c), (S - c, S), (-S + c, S), (-S, S - c), (-S, -S + c), (-S + c, -S), (S - c, -S)]


def centre_b():
    """B, "Halo": a low round trading floor of glass between cream fins under a broad roof, a door on each side, the name on
    the roof's fascia over each; from it a square tower with cut corners, glass on every floor between cream floor edges, a
    lit crown and a mast with the gilt globe turning on it; round the tower at 20 m the ticker on a great ring, carried on
    eight arms and hung from the tower by stays. Doors at +-x and +-z"""
    R, P, yr = 19.8, 0.5, 7.2
    put("stone2", 0.03, cyl(0, 0.125, 0, 22.4, 0.25, 64))
    put("concrete", 0.08, cyl(0, P / 2, 0, 21.6, P, 64))
    kcyl(0, 0, 22.4, 0, 0.25)
    kcyl(0, 0, 21.6, 0, P)
    put("pane", 0.0, cyl(0, (P + yr) / 2, 0, R, yr - P, 64))
    kcyl(0, 0, R, P, yr)
    doors = [0.0, PI / 2, PI, 3 * PI / 2]
    for i in range(48):
        a = TAU * (i + 0.5) / 48
        if any(abs((a - s + PI) % TAU - PI) < 0.27 for s in doors):
            continue
        with at(0, 0, a):
            put("cream", 0.015, bx(-0.2, P, R - 0.05, 0.2, yr, R + 0.9))
    for d in doors:
        with at(0, 0, d):
            door_b(R, P, yr)
            sign("MERIDIAN EXCHANGE", yr + 0.04, 21.25, 8.6, 0.72)
    put("cream", 0.1, cyl(0, yr + 0.4, 0, 21.2, 0.8, 64))
    put("cyan", 0.0, sector([(21.2, yr + 0.05), (21.25, yr + 0.05), (21.25, yr + 0.78), (21.2, yr + 0.78)], 0, TAU, 64))
    put("gold", 0.0, sector([(21.2, yr + 0.79), (21.22, yr + 0.79), (21.22, yr + 0.8), (21.2, yr + 0.8)], 0, TAU, 64))
    kcyl(0, 0, 21.2, yr, yr + 0.8)
    # the tower
    S, c = TWR
    plan = tower_plan(S, c)
    y0, y1 = yr + 0.8, 62.0
    put("cream", 0.14, frustum(plan, plan, P, y1))
    kbox(-S, y0, -S, S, y1, S)
    face = S - c
    for k in range(4):
        with at(0, 0, k * PI / 2):
            y = y0 + 0.6
            while y + 2.4 < y1 - 0.4:
                put("pane", 0.0, bx(-face + 0.4, y, S - 0.01, face - 0.4, y + 2.4, S + 0.004))
                y += 3.6
            for x in (-face / 3, face / 3):
                put("cream", 0.01, bx(x - 0.2, y0, S - 0.05, x + 0.2, y1 - 0.4, S + 0.25))
        with at(0, 0, k * PI / 2 + PI / 4):                                       # a cyan line up each cut corner
            dc = (2 * S - c) / math.sqrt(2)
            put("cyan", 0.0, bx(-0.5, y0, dc - 0.01, 0.5, y1, dc + 0.004))
    # the crown: a cornice, a lit band behind cream mullions, a cap; on the roof the Exchange's comms (roof_b)
    big = tower_plan(S + 0.5, c + 0.2)
    put("cyan", 0.06, frustum(big, big, y1, y1 + 0.8))
    S2 = S - 1.5
    p2 = tower_plan(S2, c - 0.6)
    put("cyan_lit", 0.0, frustum(p2, p2, y1 + 0.8, y1 + 4.2))
    for k in range(4):
        with at(0, 0, k * PI / 2):
            for i in range(5):
                x = -(S2 - c + 0.6) + (S2 - c + 0.6) * 2 * i / 4
                put("cream", 0.01, bx(x - 0.18, y1 + 0.8, S2 - 0.05, x + 0.18, y1 + 4.2, S2 + 0.2))
    put("cream", 0.06, frustum(tower_plan(S2 + 0.3, c - 0.5), tower_plan(S2 + 0.3, c - 0.5), y1 + 4.2, y1 + 5.2))
    put("gold", 0.0, frustum(tower_plan(S2 + 0.305, c - 0.5), tower_plan(S2 + 0.305, c - 0.5), y1 + 4.5, y1 + 4.62))
    kbox(-S2, y1, -S2, S2, y1 + 5.2, S2)
    roof_b(y1 + 5.2, S2 + 0.3, c - 0.5)
    # the halo: two girders, the navy web inside, the ticker outside; eight arms and eight stays
    yb, yt = 19.3, 24.0
    put("navy", 0.06, sector([(28.6, yb), (29.6, yb), (29.6, yb + 0.9), (28.6, yb + 0.9)], 0, TAU, 72))
    put("cyan", 0.06, sector([(28.6, yt), (29.6, yt), (29.6, yt + 0.9), (28.6, yt + 0.9)], 0, TAU, 72))
    put("gold", 0.0, sector([(29.6, yt + 0.32), (29.605, yt + 0.32), (29.605, yt + 0.46), (29.6, yt + 0.46)], 0, TAU, 72))
    put("navy", 0.0, sector([(28.6, yb + 0.9), (28.75, yb + 0.9), (28.75, yt), (28.6, yt)], 0, TAU, 72))
    put("gold", 0.0, sector([(28.595, yb + 2.2), (28.6, yb + 2.2), (28.6, yb + 2.32), (28.595, yb + 2.32)], 0, TAU, 72))
    ticker_drum(HALO_R, yb + 1.1, 3.4, seg=72, speed=0.011)
    for k in range(8):
        a = k * PI / 4
        d = S if k % 2 == 0 else (2 * S - c) / math.sqrt(2)
        with at(0, 0, a):
            put("cream", 0.04, frustum([(-0.45, d - 0.3), (0.45, d - 0.3), (0.35, 28.9), (-0.35, 28.9)],
                                       [(-0.45, d - 0.3), (0.45, d - 0.3), (0.35, 28.9), (-0.35, 28.9)], yb - 0.6, yb + 0.9))
            stay_b(d, yt + 0.9)
            kbox(-0.45, yb - 0.6, d, 0.45, yb + 0.9, 28.9)


def stay_b(d, yg):
    """one of the Halo's stays, in its arm's frame (+z out): from a bracket bolted to the tower's floor band (the face at z d,
    y 40.4) down to a lug on the ring's top girder (its top at yg, the stay's pin at radius 29.1). Each end a forked socket
    on a pin between two cheek plates; a turnbuckle halfway"""
    yp = 40.4
    put("steel", 0.02, bx(-0.7, yp - 0.6, d - 0.02, 0.7, yp + 0.6, d + 0.12))                # the bracket's plate
    for x in (-0.5, 0.5):
        for y in (yp - 0.42, yp + 0.42):
            put("dark", 0.0, cyl(x, y, d + 0.15, 0.07, 0.06, 6, rot=(PI / 2, 0, 0)))
    put("steel", 0.02, bx(-0.7, yg, 28.65, 0.7, yg + 0.1, 29.55))                          # the lug's plate
    p1, p2 = Vector((0, yp, d + 0.5)), Vector((0, yg + 0.6, 29.1))
    for (y, z0, z1) in ((yp, d + 0.12, d + 0.8), (yg + 0.6, None, None)):
        for sx in (-1, 1):
            if z0 is None:
                put("steel", 0.02, bx(sx * 0.22, yg + 0.1, 28.75, sx * 0.3, yg + 1.0, 29.45))
            else:
                put("steel", 0.02, bx(sx * 0.22, y - 0.4, z0, sx * 0.3, y + 0.4, z1))
    for p in (p1, p2):
        put("dark", 0.0, cyl(0, p.y, p.z, 0.09, 0.72, 8, rot=(0, 0, PI / 2)))                 # the pins
    u = (p2 - p1).normalized()
    put("dark", 0.0, strut(tuple(p1), tuple(p2), 0.1, 6))
    for p, s in ((p1, 1), (p2, -1)):
        put("steel", 0.02, strut(tuple(p), tuple(p + u * s * 1.0), 0.17, 8))                   # the forked sockets
    m = (p1 + p2) / 2
    put("steel", 0.02, strut(tuple(m - u * 0.7), tuple(m + u * 0.7), 0.15, 8))                 # the turnbuckle


def lattice_mast(h, w=0.9, slot="alu"):
    """a triangular lattice mast h tall, w across its legs, on a base plate; its top at y h"""
    pts = [(math.sin(TAU * i / 3) * w * 0.58, math.cos(TAU * i / 3) * w * 0.58) for i in range(3)]
    put("dark", 0.02, cyl(0, 0.1, 0, w * 0.9, 0.2, 8))
    for x, z in pts:
        put(slot, 0.02, strut((x, 0.2, z), (x, h, z), 0.06, 5))
    n = max(2, int(h / 1.5))
    for j in range(n + 1):
        y = 0.2 + (h - 0.2) * j / n
        for i in range(3):
            a, b = pts[i], pts[(i + 1) % 3]
            put(slot, 0.0, strut((a[0], y, a[1]), (b[0], y, b[1]), 0.035, 4))
            if j < n:
                y2 = 0.2 + (h - 0.2) * (j + 1) / n
                put(slot, 0.0, strut((a[0], y, a[1]), (b[0], y2, b[1]), 0.03, 4))
    put("dark", 0.02, cyl(0, h + 0.1, 0, w * 0.62, 0.2, 8))
    kcyl(0, 0, w * 0.6, 0, h)


def roof_b(y, S, c):
    """the Halo's roof, its top at y inside its plan (S, c): a railing round the deck; in the middle an equipment house with
    the search radar turning on it (a `spin` mark); a dish toward +x+z (the game's dish head: a `dish` mark); a tall lattice
    mast with whips, panel antennas and the red lamp toward -x-z; a short one with a yagi toward +x-z"""
    edge = tower_plan(S - 0.5, c)
    rail("alu", [(x, y, z) for x, z in edge + edge[:1]], h=1.1, r=0.05, every=2.0)
    put("cream", 0.05, bx(-2.2, y, -2.2, 2.2, y + 3.4, 2.2))                                    # the equipment house
    put("cyan", 0.02, bx(-2.25, y + 3.0, -2.25, 2.25, y + 3.4, 2.25))
    put("dark", 0.0, bx(-0.6, y, 2.2, 0.6, y + 2.1, 2.21))
    put("lamp", 0.0, bx(-0.3, y + 2.2, 2.2, 0.3, y + 2.3, 2.3))
    for x in (-1.4, 1.4):
        put("alu", 0.0, bx(x - 0.5, y + 0.8, -2.21, x + 0.5, y + 1.8, -2.2))                  # louvres
    kbox(-2.2, y, -2.2, 2.2, y + 3.4, 2.2)
    with at(0, 0, 0, y + 3.4):
        with turning("spin"):
            _radar(8.0, "cyan")
    with at(5.2, 5.2, 0, y):                                                                   # the dish's plinth
        put("dark", 0.03, cyl(0, 0.6, 0, 0.9, 1.2, 10, rt=0.7))
        kcyl(0, 0, 0.9, 0, 1.2)
        if BUILD[0]:
            mark("dish", 1.2, rim=2.8, az=round(-3 * PI / 4 + _yaw(), 4), el=-0.6)   # (az in the site frame)
        else:
            put("light", 0.04, ball(0, 3.2, 0, 2.4, 14, 6, (1, 0.35, 1)))
    with at(-5.4, -5.4, 0, y):
        lattice_mast(10.0)
        for i in range(3):                                                                    # panel antennas, on the legs
            a = TAU * i / 3
            with at(math.sin(a) * 0.9 * 0.58, math.cos(a) * 0.9 * 0.58, a):
                put("light", 0.02, bx(-0.22, 7.2, 0.02, 0.22, 8.8, 0.2))
        for x, z, hw in ((0.0, 0.0, 3.0), (0.3, 0.2, 1.8)):                                     # whips
            put("dark", 0.0, strut((x, 10.2, z), (x, 10.2 + hw, z), 0.03, 4))
        blinker(13.6, 0.4)
    with at(5.4, -5.4, 0, y):
        lattice_mast(5.0)
        put("dark", 0.0, strut((0, 5.4, -1.6), (0, 5.4, 1.6), 0.04, 4))                       # a yagi
        for k in range(6):
            put("dark", 0.0, strut((-0.5 + 0.03 * k, 5.4, -1.4 + k * 0.55), (0.5 - 0.03 * k, 5.4, -1.4 + k * 0.55), 0.02, 4))
        put("dark", 0.0, strut((0, 5.2, 0), (0, 5.4, 0), 0.05, 4))
        blinker(5.6, 0.25)


# ---- the site's own pieces ----

def yard_slab():
    """the container yard (today's, settlements.js buildMeridian): a 70 x 30 slab, the gantry's rails along its long edges
    on sleepers, buffers at their ends"""
    put("yardslab", 0.04, bx(-35, 0, -15, 35, 0.3, 15))
    kbox(-35, 0, -15, 35, 0.3, 15)
    for s in (-1, 1):
        put("steel", 0.0, bx(-35, 0.3, s * 15 - 0.25, 35, 0.55, s * 15 + 0.25))
        for x in range(-33, 34, 3):
            put("dark", 0.0, bx(x - 0.25, 0.3, s * 15 - 0.8, x + 0.25, 0.42, s * 15 + 0.8))
        for xb in (-34.2, 34.2):
            put("hazard", 0.03, bx(xb - 0.3, 0.3, s * 15 - 0.6, xb + 0.3, 1.4, s * 15 + 0.6))


def fence_run(ax, az, bx_, bz, h=2.4, every=3.0):
    """a compound fence from (ax, az) to (bx_, bz): steel posts, three aluminium rails, a yellow kick rail; its collider"""
    L = math.hypot(bx_ - ax, bz - az)
    with at(ax, az, math.atan2(bx_ - ax, bz - az)):
        n = max(1, round(L / every))
        for i in range(n + 1):
            put("steel", 0.02, bx(-0.09, 0, i * L / n - 0.09, 0.09, h, i * L / n + 0.09))
        for y in (h - 0.12, h * 0.55):
            put("alu", 0.0, bx(-0.05, y - 0.05, 0, 0.05, y + 0.05, L))
        put("hazard", 0.0, bx(-0.04, 0.15, 0, 0.04, 0.35, L))
        kbox(-0.1, 0, 0, 0.1, h, L)


def gatehouse():
    """the motor pool's gatehouse: a small cream cabin with a band of glass on three sides, a cyan roof with an overhang, a
    lamp over the door (toward -x); its front toward +z"""
    put("concrete", 0.03, bx(-2.0, 0, -1.8, 2.0, 0.2, 1.8))
    put("cream", 0.05, bx(-1.7, 0.2, -1.5, 1.7, 3.0, 1.5))
    kbox(-2.0, 0, -1.8, 2.0, 3.0, 1.8)
    put("pane", 0.0, bx(-1.4, 1.3, 1.5, 1.4, 2.4, 1.505))
    for sx in (-1, 1):
        put("pane", 0.0, bx(sx * 1.7 - 0.005 * (1 - sx), 1.3, -1.1, sx * 1.7 + 0.005 * (1 + sx), 2.4, 1.1))
    put("cyan", 0.04, bx(-2.2, 3.0, -2.0, 2.2, 3.35, 2.0))
    put("dark", 0.0, bx(-1.705, 0.2, -0.5, -1.7, 2.3, 0.5))
    put("lamp", 0.0, bx(-1.9, 2.5, -0.3, -1.7, 2.65, 0.3))


def barrier(L=7.0):
    """a gate's barrier arm along +x from its post, striped"""
    put("steel", 0.03, bx(-0.35, 0, -0.35, 0.35, 1.1, 0.35))
    kbox(-0.35, 0, -0.35, 0.35, 1.1, 0.35)
    for i in range(int(L / 0.7)):
        put("hazard" if i % 2 == 0 else "cream", 0.0 if i else 0.02, bx(0.35 + i * 0.7, 0.9, -0.07, 0.35 + (i + 1) * 0.7, 1.05, 0.07))
    put("steel", 0.0, bx(L - 0.1, 0, -0.06, L + 0.05, 0.9, 0.06))
