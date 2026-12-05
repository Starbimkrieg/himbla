# Review renders for the Meridian Exchange proposals (docs/meridian-proposals): each draft of the kit (meridian_kit.py) as
# the whole Exchange on the game's plan and its pieces side by side (meridian.py). The stage, materials and ink are
# preview_kepler.py's. Writes <target>_<view>.jpg into docs/meridian-proposals.
#
#   MOONRUNNER_REPO=<repo> blender -b --factory-startup --python tools/blender/proposals/preview_meridian.py -- [target ...]
#
# Targets: a_exchange a_pieces b_exchange b_pieces, and the two new layouts (docs/meridian-proposals/layouts.md, drawn
# with draft A's pieces) layout_ring layout_quarters (default: all). PREVIEW_OUT, PREVIEW_W / _H / _SAMPLES and PREVIEW_VIEWS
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
import math
P_ = lambda r, d, y=0.0: (math.cos(math.radians(d)) * r, y, math.sin(math.radians(d)) * r)
RING = {
    "plan": orbit(270, 89, 440, (0, 0, 0), 40),
    "aerial": orbit(40, 30, 330, (0, 4, 0), 40),
    "port": orbit(232, 28, 270, (-20, 4, -40), 40),
    "street": (P_(158, 56.5, 3.0), (0, 24, 0), 30),
    "plaza": (P_(48, 205, 2.2), (0, 16, 0), 24),
    "arcade": (P_(51, 352, 2.0), P_(63, 32, 3.4), 30),
}
QUARTERS = {
    "plan": orbit(270, 89, 440, (0, 0, 0), 40),
    "aerial": orbit(40, 30, 330, (0, 4, 0), 40),
    "port": orbit(232, 28, 270, (-40, 4, -50), 40),
    "street": ((3.0, 3.0, 158.0), (0, 24, 0), 30),
    "plaza": ((44.0, 2.2, -12.0), (-8, 16, 6), 24),
    "arcade": ((7.5, 2.0, 60.0), (10.5, 3.4, 100.0), 30),
}
S = "meridian.py"
TARGETS = {}
for d in ("a", "b"):
    TARGETS[f"{d}_exchange"] = (S, {"MER_DRAFT": d, "MER_SET": "exchange", "MER_LAYOUT": "bourse"}, EXCHANGE)
    TARGETS[f"{d}_pieces"] = (S, {"MER_DRAFT": d, "MER_SET": "pieces"}, PIECES)
TARGETS["layout_ring"] = (S, {"MER_DRAFT": "a", "MER_SET": "exchange", "MER_LAYOUT": "ring"}, RING)
TARGETS["layout_quarters"] = (S, {"MER_DRAFT": "a", "MER_SET": "exchange", "MER_LAYOUT": "quarters"}, QUARTERS)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
G["run"](TARGETS, [a for a in ARGS if a in TARGETS] or list(TARGETS))
