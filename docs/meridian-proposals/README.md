# The Meridian Exchange: proposals

The next item of `docs/code-vs-blender.md`. The Exchange's own buildings are code-built today (`settlements.js`
buildMeridian, tradeHall):
- the trading tower: three stepped octagonal tiers of white with glass bands, the ticker on a collar under a canopy, a
  cyan cone with a turning crown of boards, a spire;
- its portico: six columns, a pediment, the name, glass doors, banners;
- the trade hall: a sawtooth-roofed box with glass doors toward the avenue;
- the gate: two pylons and a beam with the name;
- the plaza's paving and benches, and the banners along the avenue.

Two drafts of a kit to replace them, each shown as the whole Exchange and piece by piece:
- The kit is `tools/blender/meridian_kit.py`, the plan `tools/blender/meridian_plan.py`. The Exchange is built by
  `tools/blender/proposals/meridian.py` and rendered by `preview_meridian.py`.
- The pictures are Cycles renders with Freestyle ink, not the game's toon shader: shapes, sizes and colours are the game's,
  the shading is softer.
- **Canvas stays canvas.** The names and the live ticker are drawn by the game on canvas. Here a name is a navy board with
  lit dashes for its letters, and the ticker a navy drum with gold dashes.
- **Stand-ins.** What is already Blender or a shared prop is drawn as plain shapes: the fountain (`casino.glb`), the
  garage, the yard's containers and gantry, the tower cranes, the pads, the flood masts and the lamps. The lab dome is the
  Kepler kit's own, and the turrets are the game's.
- The drafts have no colliders or pivots yet (the kit already places most collider calls; they do nothing in a draft).

## What both keep

**The plan:** layout A of `docs/meridian-layouts.md`, as built today:
- the tower at (0, -24), its door toward the plaza;
- the plaza and fountain at (0, 34), the avenue from there to the gate at (0, 140);
- the lab dome at (-58, 40) and the trade hall at (64, 24), facing each other across the avenue;
- the yard, cranes and garage behind the tower.

**The spots the game fixes,** checked as the Exchange is built (`meridian_plan.py` check; both pass with no problems):
- every footprint at least 2 m from every other (1 m from a kept spot);
- the chairwoman's spot at the foot of the steps (9.5, 6) clear, and the lamps either side of the steps;
- the avenue (x ±7) clear from the plaza to the gate; the gate open 26 m wide, its name board 11 m up;
- nothing tall near the name sprites over the origin (the tower's top stays more than 8 m from them).

**Sizes:** the tower keeps today's footprint and height (the plinth about 24 m out, the spire's lamp at about 70 m); the
trade hall keeps its 56 × 24 m; the gate its pylons' spots at x ±14.5; the steps end where they do today, about 3.5 m
short of the chairwoman.

**Palette:** Meridian's (style.md): white and cream, cyan trim, navy boards, gold. No wood in vacuum: the benches are
aluminium with navy seats, and today's bronze door frames are gold-anodised metal.

## The two drafts

| | A: **Bourse** (today's tower, made whole) | B: **Spire** (glass and white steel) |
|---|---|---|
| Idea | A seat of trade in stone: today's stepped octagon kept and finished, classical at the door. | A working market of glass: a round trading floor under a tower that turns as it rises. |
| Tower | Three octagonal tiers of white with ribbon windows on every floor, pilasters between them, corner piers; a cyan cornice with a gold line at each setback. The ticker on its round collar at the first setback, under a canopy hung on rods from the tier above. A glazed lantern on top, the cyan cone with today's crown of four lit boards turning round it on a collar, a gilt ring, a gilt spire with a ball, the red lamp. | A two-storey round trading floor, glazed between white fins, the ticker running round its parapet, a terrace roof with a cyan rim. On it twelve floors, each a white slab edge with glass above, tapering from 27 to 18 m across and turning an eighth of a turn from bottom to top; eight white columns follow the twist. On top a lattice globe of gilt meridians, the Exchange's emblem, turning on an axle round a lit core, the red lamp above. |
| Door | A six-column portico on a podium with three steps; the name on the entablature; a pediment with the gilt globe in a navy medallion. Gold-framed glass doors under a lit transom; banners on poles each side. | A glazed bay cut into the trading floor, under a cantilevered glass canopy on raked steel struts and rods, the name on the canopy's edge; a landing and two steps; banners on tall masts each side. |
| Trade hall | A north-light hall, its four roof teeth glazed toward the avenue, behind a colonnade the length of its front; the door under a pediment on four closer columns, the name above. | A glazed barrel vault on fifteen white arches over low white walls with a glazed band; a smaller vault crossing it out to the front for the door, the name over it. |
| Both halls' backs | Three yellow-barred loading doors under steel canopies, with concrete docks. | the same, lower (B's walls are 5 m) |
| Gate | Two stepped pylons with glass slots and lamps on top; an attic beam with the name on both faces; a gilt globe on its middle with the red lamp. | One great ring standing across the avenue, a meridian 34 m across and 26 m high, white with a lit cyan inner edge and gold lines; the name hung across it on two arms; the red lamp at its crown. |
| Plaza | Paving in three rings round the fountain, a cyan ring at the rim, six benches. | Pale paving with sixteen gilt meridian lines out from the basin, a navy rim, four curved benches, eight light bollards. |
| Banners | A cyan banner on a cross-arm, a gold band and the globe on it. | A tall cyan blade on a white mast, a lamp on top. |
| Triangles (before the game's outlines) | tower 11.2k, hall 3.1k, gate 3.6k, plaza 1.4k, a banner 0.6k | tower 10.8k, hall 4.3k, gate 1.9k, plaza 1.8k, a banner 0.3k |

**Audits:** the structure and style audits (the blender skill's) were run on both drafts' pieces:
- structure: nothing floating, no loose ends. One finding left in A, on purpose: the pediment's gilt globe is set half
  into its medallion.
- style: what's left is paint, glow and lettering with no outline, as meant.

**What changes in play:** nothing, either way. Neither draft is enterable (as today the tower and hall are solid), and the
plan, the avenue, the leader's spot and the ticker stay. Today's colliders would be rebuilt from the pieces (the stairs
and the plaza as floors).

## A: Bourse

![The Exchange from above](a_exchange_aerial.jpg)

| | |
|---|---|
| ![Down the avenue from the gate](a_exchange_avenue.jpg) | ![The portico from the plaza](a_exchange_plaza.jpg) |
| ![The tower](a_exchange_tower.jpg) | ![The trade hall from the avenue](a_exchange_hall.jpg) |

![The port side](a_exchange_port.jpg)

![A's pieces](a_pieces_all.jpg)

| | |
|---|---|
| ![The tower](a_pieces_tower.jpg) | ![Its top](a_pieces_top.jpg) |
| ![The portico](a_pieces_entrance.jpg) | ![The trade hall](a_pieces_hall.jpg) |
| ![The gate](a_pieces_gate.jpg) | ![The plaza](a_pieces_plaza.jpg) |

## B: Spire

![The Exchange from above](b_exchange_aerial.jpg)

| | |
|---|---|
| ![Down the avenue from the gate](b_exchange_avenue.jpg) | ![The doors from the plaza](b_exchange_plaza.jpg) |
| ![The tower](b_exchange_tower.jpg) | ![The trade hall from the avenue](b_exchange_hall.jpg) |

![The port side](b_exchange_port.jpg)

![B's pieces](b_pieces_all.jpg)

| | |
|---|---|
| ![The tower](b_pieces_tower.jpg) | ![The globe](b_pieces_top.jpg) |
| ![The doors](b_pieces_entrance.jpg) | ![The trade hall](b_pieces_hall.jpg) |
| ![The gate](b_pieces_gate.jpg) | ![The plaza](b_pieces_plaza.jpg) |

## To decide

**Superseded by [hub.md](hub.md)** (December 2026): one layout like the Market Ring with today's pieces kept, two new
centrepieces with the ticker wrapped round them, seen in the game itself. The drafts below and [layouts.md](layouts.md)
are kept for the record.

1. **Which draft,** or a mix (say B's tower with A's hall), as for the dens.
2. **The ticker's place in B.** It moves from 17 m up (today, and A) to the trading floor's parapet, about 10 m up and a
   little wider. The game's ticker takes its height and radius from the model, so it's a free choice.
3. **The warehouse** (`settlements.js` warehouse, listed with the Exchange in `docs/code-vs-blender.md`) isn't used at the
   Exchange: it stands only in your own town (`hometown.js`) and the Asset Row. It's left for the hometown's port.
