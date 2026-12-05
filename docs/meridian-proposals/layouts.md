# The Meridian Exchange: two new layouts

The brief (December 2026):
- a plaza all the way round the central building, which keeps the ticker wrapped round it;
- a section of its own for the motor pool and the other industrial pieces;
- more of a market: shops, stalls, trading;
- no "grand entrance": the Exchange should be open, and reachable from the ring road from any direction.

Layout A of `docs/meridian-layouts.md`, which the game has today, is the opposite. It has one gate, one avenue and the
tower at its head. These two layouts replace it. Both are drawn with draft A's pieces (README.md) so they compare as plans,
not styles; B's tower, hall and plaza fit the same spots (its trading floor is narrower than A's plinth).

- Built by `tools/blender/proposals/meridian.py` with `MER_LAYOUT=ring` or `quarters`. The plan is
  `tools/blender/meridian_plan.py` (`market_ring`, `quarters`) and the renders come from `preview_meridian.py`.
- New kit pieces, in `meridian_kit.py` and shared by both drafts:
  - **shop units:** two storeys, a lit shopfront and its door under an arcade canopy on posts, the trader's board over
    the door, offices above. Each trader has a colour of their own on the canopy's edge and the board's lettering.
    Units run in straight terraces or curved crescents.
  - **kiosks**, each with a small ticker under a canopy;
  - **quote boards** with the day's prices;
  - **warehouses**, with a north-light roof and roll-up doors; at a wholesale hall one door stands open on a lit inside;
  - **the plaza's paving** and **the streets**.
- Stand-ins as before: the fountain, the garage, the yard's containers and gantry, the cranes, the pads, the masts and the
  lamps are plain shapes. The stalls are the Kepler kit's, and the dome and turrets are real.

## What both do

- **The tower stands at the middle,** its ticker round it as today. A plaza runs all the way round, paved with lighter
  rings and gilt lines out from the tower. It has the fountain, kiosks, benches and flags on it. The chairwoman's spot is
  at the foot of the steps, as now.
- **Streets come in from the ring road on every side.** They're the traffic's own roads, joined to the ring with sweeps
  as the casino's car-park roads are. Between them, passages through the rows of shops let you walk in anywhere. There's
  no wall, gate or avenue.
- **Shops face the plaza and the streets.** Quote boards stand near each street's mouth.
- **The port is its own quarter,** in the south-west round the garage, which stays where it is (its road to the ring is
  hand-tuned). It has the container yard and gantry, two tower cranes, warehouses, a fuel farm and the flood masts. The
  game's lamps and flood masts stay shared props.
- **Kept:**
  - the lab dome, the trade hall and the fountain (moved);
  - the spare pads in the north corners (one moved in Four Quarters);
  - the four turrets (unmoved).
- **The layout check passes for both** (`meridian_plan.py` check):
  - every footprint at least 2 m from every other (1 m from a kept spot or a street);
  - 6 m off the turrets;
  - inside loc.r 150;
  - the chairwoman's spot clear.

**What the game would need besides the models:**
- **The name and HQ sprites go up.** They hang over the middle at 50 and 62 m and the tower (70 m) now stands there, so
  they'd move to about 82 and 94 m (`world.js` buildLocation; the ILMB's already hang at 95 and 110 for the same
  reason).
- **Three or four streets** as `loc.paved` roads to the ring. The traffic joins any number to the ring, but the casino's
  two are the only ones tried so far.
- **Keep-outs (`loc.keep`)** over the plaza, the streets and the bazaar, so the traffic's pads and the ring stop stay off
  them, as they do for today's avenue and yard.
- **The gate arch, the avenue and their banners go.** The flags move onto the plaza.

## Layout 1: Market Ring

![Market Ring from above](layout_ring_plan.jpg)

The tower in a round plaza 57 m out, ringed by four crescents of arcaded shops. A 4 m passage after every three
units lets you walk through. Three streets come in on the diagonals between the turrets. The fourth way in, toward the
garage, is the port's lane. Beyond the shops:

| Where (in the picture above) | What |
|---|---|
| top | the lab dome, its door toward the plaza; a spare pad either side |
| left | the trade hall, its colonnade toward the plaza |
| right | a bazaar: three rows of six stalls, a kiosk at each end |
| bottom left | two wholesale warehouses, a door of each open on a lit hall |
| bottom right | the port: the yard and gantry beside the plaza, two cranes, a warehouse and the fuel farm on the lane, the garage behind |

- **Shops:** 22 units in the crescents, 6 kiosks, 18 stalls, 3 quote boards.
- **Feel:** a round market you circle. The tower is seen across the plaza from every street, never at the end of one;
  the door faces a crescent of shops.
- **For play:** a 57 m ring of plaza to skate round, with three ways in by road and passages all round.

| | |
|---|---|
| ![The Exchange from the north-east](layout_ring_aerial.jpg) | ![The port from the south-west](layout_ring_port.jpg) |
| ![Coming in up a street](layout_ring_street.jpg) | ![The arcade round the plaza](layout_ring_arcade.jpg) |

![The plaza by the tower](layout_ring_plaza.jpg)

## Layout 2: Four Quarters

![Four Quarters from above](layout_quarters_plan.jpg)

The tower in a square plaza 108 m across, its corners cut. Four high streets go straight out along the axes to the ring
road, lined on both sides with arcaded shops (five units a side, a passage in each run). The tower's door is turned to
the plaza's corner and the fountain, so no street runs at it: down each street you see the tower's side and its ticker.
The quarters between the streets:

| Where (in the picture above) | What |
|---|---|
| top left | the trade hall, turned to face the plaza's corner; the spare pad behind it |
| top right | the lab dome; a row of shops facing the plaza's side; the other pad, moved west to make room |
| bottom left | the bazaar, its rows turned to the plaza's corner; a wholesale warehouse |
| bottom right | the port: the yard and gantry at the plaza's corner, two cranes, the fuel farm and the garage; the south street is its working street, warehouses down its port side and shops down the other |

- **Shops:** 38 units, 5 kiosks, 18 stalls, 4 quote boards.
- **Feel:** a small town's market square with four high streets: busier and denser than Market Ring, the shops along
  the streets rather than round the plaza.
- **For play:** four straight streets of about 120 m, each lined with arcades whose kerbs could be grind lines; the
  plaza's open corners are the ways in on foot.

| | |
|---|---|
| ![The Exchange from the north-east](layout_quarters_aerial.jpg) | ![The port from the south-west](layout_quarters_port.jpg) |
| ![Coming in up a high street](layout_quarters_street.jpg) | ![Under an arcade](layout_quarters_arcade.jpg) |

![The plaza by the tower](layout_quarters_plaza.jpg)

## Side by side

| | 1: Market Ring | 2: Four Quarters |
|---|---|---|
| Plaza | round, 57 m out from the tower | square, 108 m across, corners cut |
| Ways in by road | three streets on the diagonals, and the port's lane | four high streets on the axes |
| On foot | passages through the crescents all round | the plaza's open corners, passages in the street rows |
| Shops | 22 units round the plaza, 6 kiosks, 18 stalls | 38 units along the streets and the plaza's side, 5 kiosks, 18 stalls |
| The tower's door | faces a crescent of shops | turned to the plaza's corner and the fountain |
| The port | a wedge beside the plaza, its own lane | a quarter with its own street |
| Triangles, the whole Exchange as drawn (stand-ins, dome and turrets included) | 57.2k | 58.0k |

## To decide

1. **Which layout,** or a change to one (move a quarter, more or fewer streets, the tower's door elsewhere).
2. **Which draft's pieces** (README.md: A "Bourse" or B "Spire", or a mix), now that there's no gate, avenue or banners.
3. **The sprites raised** to about 82 and 94 m over the tower.
