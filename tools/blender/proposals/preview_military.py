# Review renders for the military base proposals (docs/military-proposals): each draft of the kit (military_kit.py) as a
# whole base, a post and its pieces lined up (military_base.py), in its faction's colours: A Daedalus's, B Vostok's. The stage, materials and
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
    "plan": orbit(90, 86, 300, (0, 0, 0), 40),
    "gate": ((150, 9, 34), (95, 5, 0), 30),
    "yard": ((72, 4.5, 16), (18, 8, -2), 28),
}
POST = {
    "aerial": orbit(38, 33, 205, (0, 0, 0), 40),
    "plan": orbit(90, 86, 185, (0, 0, 0), 40),
    "yard": ((46, 3.5, 12), (10, 6, -1), 28),
}
PIECES = {
    "all": orbit(84, 26, 260, (-5, 6, -22), 40),
    "bunker": orbit(64, 9, 84, (0, 9, 8)),
    "barracks": orbit(58, 10, 60, (-52, 5, 2)),
    "tower": orbit(66, 6, 100, (50, 21, 0), 35),
    "wall_out": orbit(100, 8, 50, (14, 5, -75)),
    "wall_in": orbit(250, 14, 52, (14, 5, -75)),
    "bastion_top": orbit(150, 58, 24, (40, 11, -72), 35),
    "gate": orbit(78, 10, 54, (-70, 5, -75)),
    "stores": orbit(20, 26, 70, (80, 2, -54)),
    "motor": orbit(70, 12, 62, (-100, 4, 4)),
}
S = "military_base.py"
TARGETS = {}
for d, liv in (("a", "daedalus"), ("b", "vostok")):                # (one draft per faction: Daedalus A, Vostok B)
    TARGETS[f"{d}_base"] = (S, {"MIL_DRAFT": d, "MIL_SIZE": "base", "MIL_LIV": liv, "MIL_SET": "base"}, BASE)
    TARGETS[f"{d}_post"] = (S, {"MIL_DRAFT": d, "MIL_SIZE": "post", "MIL_LIV": liv, "MIL_SET": "base"}, POST)
    TARGETS[f"{d}_pieces"] = (S, {"MIL_DRAFT": d, "MIL_SIZE": "base", "MIL_LIV": liv, "MIL_SET": "pieces"}, PIECES)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
G["run"](TARGETS, [a for a in ARGS if a in TARGETS] or list(TARGETS))
