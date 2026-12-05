# The Meridian Exchange for Blender (4.2+ / 5.x), exported to src/assets/meridian.glb: the hub layout (docs/meridian-
# proposals/hub.md; meridian_plan.py hub) and its centrepiece in both drafts (meridian_kit.py centre_a "Rotunda",
# centre_b "Halo"). PROPOSAL: the game builds it only with ?meridian=a or ?meridian=b (src/world.js buildTrade); without
# it the Exchange is today's code-built one.
#
# headless:   blender -b --python tools/blender/build_meridian.py   (or MOONRUNNER_REPO=<repo> python3 ...; MOONRUNNER_EXPORT=0
#             builds without writing)
# in Blender: exec(open(r"<repo>/tools/blender/build_meridian.py").read())
#
# three.js axes (x right, y up, +z forward), metres, the Exchange's middle at the origin (the game's location frame). Roots
# (src/models.js meridianModel; src/settlements.js buildMeridianHub lays them):
#   meridian_site        everything round the centrepiece that isn't the game's own: the plaza, kiosks, shops, bazaar, quote
#                        boards, the yard's slab and rails, the motor pool's fence and gate
#   meridian_centre_a    the centrepiece, draft A "Rotunda"
#   meridian_centre_b    the centrepiece, draft B "Halo"
# Pivots (role; extras; `yaw` the turn of the piece's +z where it matters):
#   col        colliders (wing_kit col(): box, cyl, hcyl)
#   spin       a part the game turns about y (its meshes under it): the globe
#   ticker     the live ticker, a canvas drum (`r`, `h`, `speed`), at its foot; blinker  a red lamp (`r`)
#   sign       a name in canvas (`text`, `w`, `h`, `back`, `yaw`), at the board's foot; quotes  a quote board's canvas (`w`, `h`)
#   street     a street to the ring road (`x0`, `z0`, `x1`, `z1`): the game's paved road (loc.paved, ring)
#   keep       ground kept clear of traffic pads, the ring stop and the defence pylons (`r`)
#   crates     a container stack (`n`, `yaw`, `f`: the liveries bottom first, comma-separated), on the yard (y 0.3)
#   gantry, crane, garage, dome, hall, warehouse, fountain, pad, lamp, mast, flag, leader: where the game builds its own
#              (crane `h` `jib` `speed` `phase`; gantry `speed` `phase` `travel` `lane`; dome `r`; hall `w` `d`;
#              warehouse `w` `d` `h`; pad `kind` "ship" / "bus" and `r`; lamp, mast and flag `h`)
# Slots: the kits' (src/models.js MERIDIAN_TOON / MERIDIAN_GLOW).

import bpy, math, os

REPO = os.environ.get("MOONRUNNER_REPO") or os.path.abspath(os.path.join(os.path.dirname(globals().get("__file__", ".")), "..", ".."))
OUT = os.environ.get("MERIDIAN_OUT") or os.path.join(REPO, "src", "assets", "meridian.glb")
COLL = "Meridian"
PFX = "meridian_"
ROOT = None
exec(open(os.path.join(REPO, "tools", "blender", "meridian_kit.py"), encoding="utf-8").read(), globals())
BUILD[0] = True
A = True
exec(open(os.path.join(REPO, "tools", "blender", "meridian_plan.py"), encoding="utf-8").read(), globals())
MADE = []

for name, site, centre in (("meridian_site", True, None), ("meridian_centre_a", False, "a"), ("meridian_centre_b", False, "b")):
    ROOT = pivot(name, (0, 0, 0), None)
    PFX = name + "_"
    hub(site=site, centre=centre)
    made = flush_all(ROOT, PFX)
    MADE.extend(made)
    roles = {}
    for o in ROOT.children_recursive:
        if o.type == "EMPTY":
            roles[o.get("role", "?")] = roles.get(o.get("role", "?"), 0) + 1
    print(f"{name}: {tri_count(made)} tris, {len(made)} meshes, {roles}")
    if site:
        check("hub")

_clash = [o.name for o in C.objects if o.name[-4:-3] == "." and o.name[-3:].isdigit()]
assert not _clash, f"object names must be unique, Blender renamed {_clash[:3]}"
audit_flips(MADE)
print("meridian:", tri_count(MADE), "triangles,", len(C.objects), "objects")
if os.environ.get("MOONRUNNER_EXPORT", "1") == "1":
    export(OUT, list(C.objects))
