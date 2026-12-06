# The Helium-3 Exchange for Blender (4.2+ / 5.x), exported to src/assets/helium.glb: the works, the drive and the plaza
# (helium_plan.py helium) and the office in both drafts (helium_kit.py office_a "Ledger", office_b "Holder"; docs/helium-
# proposals). PROPOSAL: the game builds it only with ?helium=a or ?helium=b (src/world.js buildMine); without it the
# Exchange is today's code-built one.
#
# headless:   blender -b --python tools/blender/build_helium.py   (or MOONRUNNER_REPO=<repo> python3 ...; MOONRUNNER_EXPORT=0
#             builds without writing)
# in Blender: exec(open(r"<repo>/tools/blender/build_helium.py").read())
#
# three.js axes (x right, y up, +z forward), metres, the Exchange's middle at the origin (the game's location frame). Roots
# (src/models.js heliumModel; src/settlements.js buildHeliumHub lays them):
#   helium_site        everything but the office: the bank, the excavator, the conveyor, the crusher, the refinery, stacks,
#                      radiators, cold boxes, the derrick, the spheres, pipe racks, the filling shed, canister racks, the
#                      yard's slab, the plaza and monument, the car park, quote boards
#   helium_office_a    the office, draft A "Ledger"
#   helium_office_b    the office, draft B "Holder"
#   helium_stacker     a reach stacker (the game drives it): `lift` the boom (pitched about x at its heel), under it
#                      `spreader` (kept level), under that `box` (where the carried container hangs: its top middle)
#   helium_truck       a haul truck: `lift` the bed (tipped about x at its rear hinge), under it `load` (the ore, shown when full)
# Pivots (role; extras; `yaw` the turn of the piece's +z where it matters):
#   col        colliders (wing_kit col(): box, cyl, hcyl)
#   wheel      the bucket wheel (its meshes under it), turning about its axle, the pivot's x turned by `yaw` (`speed`)
#   drill      the drill string (its meshes under it), pumping up `travel` m and turning
#   arm        a loading arm over the pit's north bay (its meshes under it, built down), swung up about the pivot's x (turned
#              by `yaw`) while no tank car stands under it
#   belt       the ore conveyor's path for the game's ore lumps (`pts`: "x,y,z;..." in the place's frame)
#   ticker     the live ticker, a canvas drum (`r`, `h`, `speed`), at its foot; blinker  a red lamp (`r`)
#   sign       a name in canvas (`text`, `w`, `h`, `yaw`), at the board's foot; quotes  a quote board's canvas (`w`, `h`,
#              `yaw`)
#   street     a road to the ring (`x0`, `z0`, `x1`, `z1`): the game's paved road (loc.paved, ring)
#   keep       ground kept clear of traffic pads, the ring stop and the defence pylons (`r`)
#   crates     a container stack (`n`, `yaw`, `f`: the liveries bottom first), on the yard (y 0.3)
#   slot       a slot of moved containers: `n` stacked (`f` liveries) and on top the one the stackers or the gantry move
#              (`full` at the start)
#   mover      a vehicle the game drives round a closed loop (`model` stacker / truck, `speed`, `phase`; `pts` "x,z,F|R,wait,act;...":
#              F drives forward into the point, R backs into it; act slot:<id> or load / dump)
#   pit        the land-trains' pit stop: `pts` "x,z;..." its one-way circuit off the haul road, `stops` "x,z;..." where the
#              tractors stand, `trailers` "d,..." each trailer's distance behind its tractor (traffic.js pitLane)
#   gantry     the pit's gantry crane (build_gantry.py), travelling along x from `x0` to `x1`
#   truck      a parked truck (on jacks)
#   solar      the game's solar field (`rows`, `cols`)
#   crane, pad, lamp, mast, flag: where the game builds its own (crane `h` `jib` `speed` `phase`; pad `kind` "ship" / "bus"
#              and `r`; lamp, mast and flag `h`)
# Slots: the kits' (src/models.js HELIUM_TOON / HELIUM_GLOW).

import bpy, math, os

REPO = os.environ.get("MOONRUNNER_REPO") or os.path.abspath(os.path.join(os.path.dirname(globals().get("__file__", ".")), "..", ".."))
OUT = os.environ.get("HELIUM_OUT") or os.path.join(REPO, "src", "assets", "helium.glb")
COLL = "Helium"
PFX = "helium_"
ROOT = None
exec(open(os.path.join(REPO, "tools", "blender", "meridian_kit.py"), encoding="utf-8").read(), globals())
exec(open(os.path.join(REPO, "tools", "blender", "helium_kit.py"), encoding="utf-8").read(), globals())
BUILD[0] = True
exec(open(os.path.join(REPO, "tools", "blender", "helium_plan.py"), encoding="utf-8").read(), globals())
MADE = []

for name, site, office_draft in (("helium_site", True, None), ("helium_office_a", False, "a"), ("helium_office_b", False, "b")):
    ROOT = pivot(name, (0, 0, 0), None)
    PFX = name + "_"
    if site:
        FP.clear()
        TALL.clear()
    helium(site=site, office_draft=office_draft)
    made = flush_all(ROOT, PFX)
    MADE.extend(made)
    roles = {}
    for o in ROOT.children_recursive:
        if o.type == "EMPTY":
            roles[o.get("role", "?")] = roles.get(o.get("role", "?"), 0) + 1
    print(f"{name}: {tri_count(made)} tris, {len(made)} meshes, {roles}")
    if not site:
        check(f"site + office {office_draft}")
        TALL.pop()
        FP[:] = [f for f in FP if not f[0].startswith("office")]
    else:
        check("site")

for name, fn in (("helium_stacker", reach_stacker), ("helium_truck", haul_truck)):
    ROOT = pivot(name, (0, 0, 0), None)
    PFX = name + "_"
    fn()
    made = flush_all(ROOT, PFX)
    MADE.extend(made)
    print(f"{name}: {tri_count(made)} tris, {len(made)} meshes")

_clash = [o.name for o in C.objects if o.name[-4:-3] == "." and o.name[-3:].isdigit()]
assert not _clash, f"object names must be unique, Blender renamed {_clash[:3]}"
audit_flips(MADE)
print("helium:", tri_count(MADE), "triangles,", len(C.objects), "objects")
if os.environ.get("MOONRUNNER_EXPORT", "1") == "1":
    export(OUT, list(C.objects))
