# Review renders for the pirate den proposals (docs/pirate-proposals): each draft of the kit (pirate_kit.py) as a den, as
# Rustmoon Hold, as a camp and its pieces lined up (pirate_den.py). The stage, materials and ink are preview_kepler.py's
# (sunlit, though the dens are on the dark side, so the shapes and colours show). Writes <target>_<view>.jpg into
# docs/pirate-proposals.
#
#   MOONRUNNER_REPO=<repo> blender -b --factory-startup --python tools/blender/proposals/preview_pirate.py -- [target ...]
#
# Targets: a_den a_hold a_camp a_pieces b_den b_hold b_camp b_pieces (default: all). PREVIEW_OUT, PREVIEW_W / _H /
# _SAMPLES and PREVIEW_VIEWS as preview_kepler.py.

import os, sys

REPO = os.environ.get("MOONRUNNER_REPO") or os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
os.environ["MOONRUNNER_REPO"] = REPO
_lib = os.path.join(REPO, "tools", "blender", "proposals", "preview_kepler.py")
G = {"__file__": _lib, "__name__": "__preview_lib__", "PREVIEW_LIB": True}
exec(open(_lib, encoding="utf-8").read(), G)
orbit = G["orbit"]
OUT = os.environ.get("PREVIEW_OUT") or os.path.join(REPO, "docs", "pirate-proposals")
os.makedirs(OUT, exist_ok=True)
G["OUT"] = OUT

DEN = {
    "aerial": orbit(62, 34, 250, (0, 0, -4), 40),
    "plan": orbit(90, 86, 235, (0, 0, 0), 40),
    "yard": ((16, 4.5, 22), (-2, 6, -40), 28),
    "lookout": orbit(30, 8, 42, (-30, 9, 30), 35),
}
HOLD = {
    "aerial": orbit(62, 36, 300, (0, 0, -4), 40),
    "plan": orbit(90, 86, 265, (0, 0, 0), 40),
}
HOLD_GATE = {"a": ((-88, 6, 116), (-40, 5, 48), 30), "b": ((84, 6, 58), (40, 4, 26), 30)}
CAMP = {
    "aerial": orbit(70, 36, 115, (0, 0, 2), 40),
    "close": orbit(40, 9, 44, (14, 2.5, 8), 32),
}
PIECES = {
    "all": orbit(80, 34, 150, (6, 4, 34), 40),
    "hall": orbit(68, 12, 62, (0, 6, 0), 35),
    "hall_in": ((8, 2.5, 13), (-4, 3, -3), 26),
    "shacks": orbit(78, 9, 40, (-2, 3, 34), 32),
    "lookout": orbit(62, 12, 46, (32, 9, 34), 35),
    "wall": orbit(110, 9, 62, (0, 4, 64), 35),
    "camp": orbit(58, 16, 34, (-40, 2, 36), 32),
}
S = "pirate_den.py"
TARGETS = {}
for d in ("a", "b"):
    TARGETS[f"{d}_den"] = (S, {"PIR_DRAFT": d, "PIR_SET": "den"}, DEN)
    TARGETS[f"{d}_hold"] = (S, {"PIR_DRAFT": d, "PIR_SET": "hold"}, {**HOLD, "gate": HOLD_GATE[d]})
    TARGETS[f"{d}_camp"] = (S, {"PIR_DRAFT": d, "PIR_SET": "camp"}, CAMP)
    TARGETS[f"{d}_pieces"] = (S, {"PIR_DRAFT": d, "PIR_SET": "pieces"}, PIECES)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
G["run"](TARGETS, [a for a in ARGS if a in TARGETS] or list(TARGETS))
