# The Meridian Exchange: the hub, and two centrepieces

The brief (December 2026), after seeing today's Exchange again:
- keep the stock ticker wrapped round the central building, on a small plaza round it;
- a logistics hub where the cranes and shipping containers stand, next to the helipads;
- the motor pool in an area of its own;
- a shopping district;
- a layout like the Market Ring (layouts.md);
- everything else as it looks today, cranes and containers as detailed as now. Only the central building is reworked:
  two drafts.

**These pictures are the game itself**, not renders. `meridian.glb` is built in Blender and the game lays it out, then
stands today's own models at its marks:
- the tower cranes, the container gantry and the containers;
- the garage, the lab dome, the trade hall and the warehouses;
- the fountain with its dollar, the transit pads, the lamps, flood masts and flags.

The cranes, gantry, containers, garage and dome are already Blender models (`crane.glb`, `gantry.glb`, `garage.glb`,
`kepler.glb`). The renders in README.md and layouts.md drew them as plain stand-ins, which is why they looked bare there.

To see it: `?meridian=a` (Rotunda) or `?meridian=b` (Halo) on the game's URL. Without it the Exchange is today's. The
Asset Row has both under Headquarters ("MERIDIAN HUB A / B (PROPOSAL)").

## The layout

![The hub from above (north at the top)](hub_plan.jpg)

| Where | What |
|---|---|
| middle | the centrepiece, a door on each side, on a round plaza 50 m out: the fountain, five kiosks with their own small tickers, benches, lamps, two flags at the high street's mouth |
| south (bottom) | the shopping district: a crescent of 10 arcaded shops round the plaza's south half, in two runs with passages, the high street out to the ring road lined with 8 more, a bazaar of 18 stalls, a market corner with kiosks and a quote board |
| east (right) | today's trade hall, its doors toward the plaza |
| west (left) | the lab dome, its door toward the plaza; a wholesale warehouse on the west street |
| north-west (top left) | the motor pool: today's garage at its fixed spot, in a fenced compound with an apron of parking bays, a gate with a barrier and a gatehouse toward the middle. The ring road's side stays open for the garage's own road. |
| north (top) | the logistics hub: today's container yard (slab, rails, 16 stacks in freight liveries) under its gantry, the two tower cranes, a warehouse with its doors on the yard, two flood masts, and the Exchange's three transit pads beside the yard (the freighter's, orange; the two shuttles', blue) |

- **Three streets** come in from the ring road: south (the high street, from the world's south road), west, and
  east-north-east between the hall and the hub. They're traffic roads joined to the ring as the casino's are. A quote
  board stands near each street's mouth. There's no gate or avenue, and the plaza is open on foot all round.
- **The flights land at the hub.** The Exchange's shuttle and freighter lines are pinned to its own pads, as the ILMB's
  are (`loc.transitPads`). The line from Shackleton now pins its far end too (`traffic.js`).
- **The name and HQ signs** hang higher, at 90 and 102 m, clear of the Halo's mast.
- **The layout check passes** (`meridian_plan.py` check): every footprint at least 2 m from every other, 6 m off the
  turrets (unmoved), inside loc.r 150, the chairwoman's spot clear.

| | |
|---|---|
| ![The high street from the ring road](hub_street.jpg) | ![The logistics hub: yard, gantry, cranes, warehouse and pads](hub_logistics.jpg) |
| ![The motor pool's compound and gate](hub_motorpool.jpg) | |

## A: Rotunda

![Rotunda from above](hub_a_aerial.jpg)

Three round drums stepping in, like a stack of coins, **each with the live ticker under its cornice**. The middle one
runs the other way.
- **Trading floor:** glazed between cream pilasters, a door on each side under a cantilevered cyan canopy with the name
  on its fascia, round steps all round.
- **Upper drums:** ribbon windows.
- **Top:** a glazed lantern, a cyan dome with gold ribs, the gilt globe turning on its spire, the red lamp. About 59 m
  to the lamp.

| | |
|---|---|
| ![Rotunda from the plaza](hub_a_centre.jpg) | ![Rotunda's top and the hub behind](hub_a_top.jpg) |

## B: Halo

![Halo from above](hub_b_aerial.jpg)

**Picked** (December 2026), with two changes asked for: hooks for the stays, and the roof's globe swapped for the
Exchange's comms. A glass tower inside a **great ring of prices**:
- **Ticker ring:** 59 m across and 20 m up, on cyan and navy girders, carried on eight arms from the tower and hung from
  it by eight stays.
- **The stays' hooks:** each stay hangs from a steel bracket bolted to the tower's floor band at 40 m and comes down to a
  lug on the ring's top girder. At both ends a forked socket sits on a pin between two cheek plates, and a turnbuckle is
  set halfway.
- **Base:** a low round trading floor of glass between cream fins, a door on each side under the broad roof's fascia
  and the name.
- **Tower:** square with cut corners, glass on every floor between cream floor edges, a cyan line up each corner.
- **Top:** a lit crown, and on the railed roof the Exchange's comms: an 8 m search radar turning on an equipment house,
  a dish (the game's dish head), a 10 m lattice mast with panel antennas, whips and the red lamp, and a short mast with a
  yagi. About 81 m to the lamp.

| | |
|---|---|
| ![Halo from the plaza](hub_b_centre.jpg) | ![Halo's ring and the hub behind](hub_b_top.jpg) |
| ![A stay's bracket on the tower](hub_b_hooks.jpg) | ![A stay's lug on the ring](hub_b_lug.jpg) |
| ![The roof: radar, dish, masts](hub_b_roof.jpg) | ![Halo up the high street](hub_b_street.jpg) |

## How it's built

- `tools/blender/build_meridian.py` -> `src/assets/meridian.glb`:
  - three roots: `meridian_site` and the two centrepieces;
  - the pieces in `meridian_kit.py` (centre_a, centre_b; the yard slab ported from today's code; the fence, gate and
    gatehouse; the shops, kiosks, quote boards and plaza from the earlier layouts);
  - the plan in `meridian_plan.py` hub().
- `src/settlements.js` buildMeridianHub lays it, `src/world.js` buildTrade picks it.
- Colliders come from the pieces (the plinths and the yard's slab as floors). The tickers, names and quote boards are
  canvas with the live market.
- Triangles, before the game's outlines: site 18.0k, Rotunda 16.0k, Halo 11.1k (the game's own pieces not counted).
- Audits:
  - structure: nothing floating. The loose ends are the Rotunda's spire tip (the game's blinking lamp sits there) and
    the Halo's whips and yagi elements, free-ended as antennas are.
  - style: the unoutlined parts are the paint and trim (gold lines, shop colours, fence rails, door leaves), as meant.

## To decide

1. ~~**Which centrepiece**~~: B, Halo.
2. **The layout:** as it stands, or moved about (the districts' places, the number of streets).
3. **When it's picked:** it becomes the Exchange for everyone, and today's code-built tower, gate, avenue and plaza go.
