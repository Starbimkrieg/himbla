# Review renders for the military base proposals (docs/military-proposals): each draft of the kit (military_kit.py) as a
# whole base in Vostok's colours, a post in Daedalus's, and its pieces lined up (military_base.py). The stage, materials and
# ink are preview_kepler.py's. Writes <target>_<view>.jpg into docs/military-proposals.
#
#   MOONRUNNER_REPO=<repo> blender -b --factory-startup --python tools/blender/proposals/preview_military.py -- [target ...]
#
# Targets: a_base a_post a_pieces b_base b_post b_pieces (default: all). PREVIEW_OUT, PREVIEW_W / _H / _SAMPLES and
# PREVIEW_VIEWS as preview_kepler.py.

import os, sys

REPO = os.environ.get("MOONRUNNER_REPO") or os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
os.environ["MOONRUNNER_REPO"] = REPO
_lib = os.path.join(REPO, "tools", "blender", "proposals", "preview_kepler.py")
G = {"__file__": _lib, "__name__": "__preview_lib__", "PREVIEW_LIB": True}
exec(open(_lib, encoding="utf-8").read(), G)
orbit = G["orbit"]
OUT = os.environ.get("PREVIEW_OUT") or os.path.join(REPO, "docs", "military-proposals")
os.makedirs(OUT, exist_ok=True)
G["OUT"] = OUT                                             # (shoot() writes where the library's OUT says)

BASE = {
    "aerial": orbit(38, 33, 330, (0, 0, 0), 40),
    "gate": ((150, 9, 34), (95, 5, 0), 30),
    "yard": ((-6, 4.5, 70), (0, 8, 0), 28),
}
POST = {
    "aerial": orbit(38, 33, 205, (0, 0, 0), 40),
    "yard": ((16, 3.5, 46), (0, 6, 4), 28),
}
PIECES = {
    "all": orbit(84, 22, 210, (8, 6, -18), 40),
    "bunker": orbit(64, 9, 74, (0, 8, 6)),
    "barracks": orbit(58, 10, 52, (-48, 4, 2)),
    "tower": orbit(66, 6, 92, (46, 18, 0), 35),
    "wall_out": orbit(104, 8, 46, (12, 5, -75)),
    "wall_in": orbit(252, 14, 50, (12, 5, -75)),
    "gate": orbit(78, 10, 50, (-70, 5, -75)),
    "stores": orbit(40, 24, 62, (76, 2, -52)),
}
S = "military_base.py"
TARGETS = {}
for d in ("a", "b"):
    TARGETS[f"{d}_base"] = (S, {"MIL_DRAFT": d, "MIL_SIZE": "base", "MIL_LIV": "vostok", "MIL_SET": "base"}, BASE)
    TARGETS[f"{d}_post"] = (S, {"MIL_DRAFT": d, "MIL_SIZE": "post", "MIL_LIV": "daedalus", "MIL_SET": "base"}, POST)
    TARGETS[f"{d}_pieces"] = (S, {"MIL_DRAFT": d, "MIL_SIZE": "base", "MIL_LIV": "vostok", "MIL_SET": "pieces"}, PIECES)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
G["run"](TARGETS, [a for a in ARGS if a in TARGETS] or list(TARGETS))
