# The pirate places for Blender (4.2+ / 5.x), exported to src/assets/pirate.glb: the mix picked from docs/pirate-proposals,
# draft B "Stackyard" for the three dens and the camps, draft A "Boneyard" (its wrecks banked with regolith) for Rustmoon
# Hold, each place whole on the plan (pirate_plan.py; the pieces are pirate_kit.py's). Each place's layout check must pass.
#
# headless:   blender -b --python tools/blender/build_pirate.py   (or MOONRUNNER_REPO=<repo> python3 ...; MOONRUNNER_EXPORT=0
#             builds without writing)
# in Blender: exec(open(r"<repo>/tools/blender/build_pirate.py").read())
#
# three.js axes (x right, y up, +z forward), metres, the place's middle at the origin. Roots, each a whole place
# (src/models.js pirateModel; src/settlements.js buildDen, buildPirateCamp lay them):
#
#   pirate_den    a den (Scrapjaw Gulch, Blackrock Den, Gloom Harbor; the game turns it per den)
#   pirate_hold   Rustmoon Hold
#   pirate_camp   a pirate camp
#
# Pivots (role):
#   col          colliders (wing_kit col(): box, cyl, hcyl)
#   searchlight  the searchlight on the lookout (its meshes under it): the game turns it and adds the beam
#   crates       a stack of standard cargo containers (extras `n`, `yaw`): the game stacks them in looted liveries
#   fire         a fire (extra `s`, its size): the game's flicker
# Slots: pirate_kit.py's (src/models.js PIRATE_TOON / PIRATE_GLOW).

import bpy, math, os

REPO = os.environ.get("MOONRUNNER_REPO") or os.path.abspath(os.path.join(os.path.dirname(globals().get("__file__", ".")), "..", ".."))
OUT = os.environ.get("PIRATE_OUT") or os.path.join(REPO, "src", "assets", "pirate.glb")
COLL = "Pirate"
PFX = "pirate_"
ROOT = None
exec(open(os.path.join(REPO, "tools", "blender", "pirate_kit.py"), encoding="utf-8").read(), globals())
BUILD[0] = True
A = False
exec(open(os.path.join(REPO, "tools", "blender", "pirate_plan.py"), encoding="utf-8").read(), globals())
MADE = []
SLOTS = set()

for name, draft, make in (("den", False, lambda: den()), ("hold", True, lambda: (den(hold=True), hold_wall())),
                          ("camp", False, lambda: camp())):
    A = draft
    reset()
    ROOT = pivot(f"pirate_{name}", (0, 0, 0), None)
    PFX = f"pirate_{name}_"
    make()
    assert check(name) == 0, f"pirate_{name}: the layout check failed"
    made = flush_all(ROOT, PFX)
    MADE.extend(made)
    SLOTS.update(o.get("slot", "?") for o in made)
    roles = {}
    for o in ROOT.children_recursive:
        if o.type == "EMPTY":
            roles[o.get("role", "?")] = roles.get(o.get("role", "?"), 0) + 1
    print(f"pirate_{name}: {tri_count(made)} tris, {len(made)} meshes, {roles}")
    pts = [o.matrix_world @ v.co for o in made for v in o.data.vertices]          # (Blender z up: three.js z is -y)
    for yaw in ((0.0, 2.2, -1.9) if name == "den" else (0.0,)):                  # (src/locations.js DEN_YAW)
        c, s_ = math.cos(yaw), math.sin(yaw)
        xs = [p.x * c + -p.y * s_ for p in pts]
        zs = [-p.x * s_ + -p.y * c for p in pts]
        print(f"  turned {yaw}: x {min(xs):.1f} to {max(xs):.1f}, z {min(zs):.1f} to {max(zs):.1f}")

_clash = [o.name for o in C.objects if o.name[-4:-3] == "." and o.name[-3:].isdigit()]
assert not _clash, f"object names must be unique, Blender renamed {_clash[:3]}"
audit_flips(MADE)
print("pirate slots:", {s: f"0x{HEX[s]:06X}" + (" glow" if s in GLOW_SLOTS else "") for s in sorted(SLOTS) if s in HEX})
print("pirate:", tri_count(MADE), "triangles,", len(C.objects), "objects")
if os.environ.get("MOONRUNNER_EXPORT", "1") == "1":
    export(OUT, list(C.objects))
