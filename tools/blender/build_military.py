# The military bases for Blender (4.2+ / 5.x), exported to src/assets/military.glb: the four bases whole, one draft of the
# kit per faction (docs/military-proposals: A "Redoubt" for Daedalus, B "Blockhouse" for Vostok), on the revised plan with
# the wall's gap left open (military_plan.py; the pieces are military_kit.py's).
#
# headless:   blender -b --python tools/blender/build_military.py   (or MOONRUNNER_REPO=<repo> python3 ...; MOONRUNNER_EXPORT=0
#             builds without writing)
# in Blender: exec(open(r"<repo>/tools/blender/build_military.py").read())
#
# three.js axes (x right, y up, +z forward), metres, the base's middle at the origin, the gap in its wall at +x. Roots, each a
# whole base (src/models.js militaryModel; src/settlements.js dressMilitary lays it):
#
#   military_a_base   Daedalus Citadel          military_a_post   the Daedalus Forward Post
#   military_b_base   Bastion Vostok-9          military_b_post   the Vostok-4 Outpost
#
# Root extras: `road0`, `road1` (the road out along +x, from the bunker's apron to past the wall: the game lays it as a road
# strip). Pivots (role):
#   col          colliders (wing_kit col(): box, cyl, hcyl)
#   mount        a gun's seat on a bastion (extra `wall`): the game stands its turret there (enemies.setupBase)
#   radar        the radar head on the command bunker (its meshes under it): the game turns it
#   searchlight  the searchlight on its tower (its meshes under it): the game turns it and adds the beam
#   crates       a stack of standard cargo containers (extras `n`, `yaw`): the game stacks them (cargoStack)
#   dish, flag, mast  where the game stands the radio dish, the flag and the flood masts
# Slots: military_kit.py's (src/models.js MILITARY_TOON / MILITARY_GLOW); `daedalus` / `vostok` the faction's colour,
# `daedalus_lit` / `vostok_lit` its glow; `cleared` is graded ground (the game's material).

import bpy, math, os

REPO = os.environ.get("MOONRUNNER_REPO") or os.path.abspath(os.path.join(os.path.dirname(globals().get("__file__", ".")), "..", ".."))
OUT = os.environ.get("MILITARY_OUT") or os.path.join(REPO, "src", "assets", "military.glb")
COLL = "Military"
PFX = "military_"
ROOT = None
exec(open(os.path.join(REPO, "tools", "blender", "military_kit.py"), encoding="utf-8").read(), globals())
BUILD[0] = True
exec(open(os.path.join(REPO, "tools", "blender", "military_plan.py"), encoding="utf-8").read(), globals())
GATE[0] = False
MADE = []

for D, LIV in (("a", "daedalus"), ("b", "vostok")):
    A = D == "a"
    for size in ("base", "post"):
        name = f"military_{D}_{size}"
        ROOT = pivot(name, (0, 0, 0), None)
        PFX = name + "_"
        r0, r1 = base(size == "post")
        ROOT["road0"], ROOT["road1"] = round(r0, 2), round(r1, 2)
        made = flush_all(ROOT, PFX)
        MADE.extend(made)
        kids = [o for o in ROOT.children_recursive if o.type == "EMPTY"]
        roles = {}
        for o in kids:
            roles[o.get("role", "?")] = roles.get(o.get("role", "?"), 0) + 1
        print(f"{name}: {tri_count(made)} tris, {len(made)} meshes, {roles}")

_clash = [o.name for o in C.objects if o.name[-4:-3] == "." and o.name[-3:].isdigit()]
assert not _clash, f"object names must be unique, Blender renamed {_clash[:3]}"
audit_flips(MADE)
print("military:", tri_count(MADE), "triangles,", len(C.objects), "objects")
if os.environ.get("MOONRUNNER_EXPORT", "1") == "1":
    export(OUT, list(C.objects))
