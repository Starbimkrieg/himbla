# Review renders for the Meridian Exchange proposals (docs/meridian-proposals): each draft of the kit (meridian_kit.py) as
# the whole Exchange on the game's plan and its pieces side by side (meridian.py). The stage, materials and ink are
# preview_kepler.py's. Writes <target>_<view>.jpg into docs/meridian-proposals.
#
#   MOONRUNNER_REPO=<repo> blender -b --factory-startup --python tools/blender/proposals/preview_meridian.py -- [target ...]
#
# Targets: a_exchange a_pieces b_exchange b_pieces (default: all). PREVIEW_OUT, PREVIEW_W / _H / _SAMPLES and PREVIEW_VIEWS
# as preview_kepler.py.

import os, sys

REPO = os.environ.get("MOONRUNNER_REPO") or os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
os.environ["MOONRUNNER_REPO"] = REPO
_lib = os.path.join(REPO, "tools", "blender", "proposals", "preview_kepler.py")
G = {"__file__": _lib, "__name__": "__preview_lib__", "PREVIEW_LIB": True}
exec(open(_lib, encoding="utf-8").read(), G)
orbit = G["orbit"]
OUT = os.environ.get("PREVIEW_OUT") or os.path.join(REPO, "docs", "meridian-proposals")
os.makedirs(OUT, exist_ok=True)
G["OUT"] = OUT

EXCHANGE = {
    "aerial": orbit(66, 30, 330, (0, 8, 8), 40),
    "avenue": ((7, 3.2, 168), (0, 22, -24), 30),
    "plaza": ((-16, 2.6, 52), (2, 16, -16), 26),
    "tower": orbit(58, 14, 120, (0, 30, -24), 35),
    "hall": ((24, 3.0, 54), (64, 7, 22), 30),
    "port": orbit(252, 24, 230, (0, 12, -60), 40),
}
PIECES = {
    "all": orbit(78, 22, 210, (0, 14, 40), 40),
    "tower": orbit(70, 8, 150, (0, 34, 0), 35),
    "entrance": orbit(96, 4, 50, (0, 8, 22), 30),
    "top": orbit(64, 10, 46, (0, 54, 0), 35),
    "hall": orbit(62, 10, 80, (0, 5, 90), 35),
    "gate": orbit(74, 6, 52, (-70, 9, 40), 35),
    "plaza": orbit(80, 24, 40, (70, 1, 40), 35),
}
S = "meridian.py"
TARGETS = {}
for d in ("a", "b"):
    TARGETS[f"{d}_exchange"] = (S, {"MER_DRAFT": d, "MER_SET": "exchange"}, EXCHANGE)
    TARGETS[f"{d}_pieces"] = (S, {"MER_DRAFT": d, "MER_SET": "pieces"}, PIECES)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
G["run"](TARGETS, [a for a in ARGS if a in TARGETS] or list(TARGETS))
