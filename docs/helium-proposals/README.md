# The Helium-3 Exchange: a Meridian works round its office

The brief (December 2026): the Helium-3 Exchange should be more of an industrial area, still in Meridian's style, with a
large office as the main building, a standout piece that isn't in the middle.

Today's Exchange is code-built (`settlements.js` buildHelium): an excavator on a heap, a conveyor, a derrick, four spheres,
a trading hall with a ticker and a tower crane, spread thinly round the middle. This proposal rebuilds it in Blender:
- today's pieces made whole and in Meridian's colours (cream and white, cyan trim, navy boards, gold lines; the machines in
  hazard yellow, as the Exchange's cranes);
- more of the works: the crusher house, the refinery hall, stacks, ore silos, cold boxes, a radiator field, a substation,
  pipe racks, the filling shed and canister racks, a container yard;
- the office in two drafts, both standing beside the drive in, off to the south-west.

**These pictures are the game itself**, not renders. `helium.glb` is built in Blender and the game lays it out, then stands
its own models at the build's marks: the tower crane, the containers, the transit pads, lamps, flood masts and flags.

To see it: `?helium=a` (Ledger) or `?helium=b` (Holder) on the game's URL. Without it the Exchange is today's. The Asset
Row has both under Science ("HELIUM-3 A / B (PROPOSAL)").

## The layout

![The Exchange from above (north at the top), with the Ledger](plan.jpg)

| Where | What |
|---|---|
| north-west | the mine: the bank in two benches, the bucket-wheel excavator biting its toe (the wheel turns), its ore riding the conveyor up to the crusher house |
| north | the crusher house with its stair tower and the gallery into the refinery hall; two stacks behind it; ore silos; two heat radiators |
| north-east | the cold boxes, the derrick (its drill string pumps and turns) |
| middle | a fenced substation; the open ground the name sign hangs over |
| east | four Horton spheres, pipe racks from the cold boxes to them and on to the filling shed |
| south-east | the haul road in from the ring; the filling shed with canister racks on one side, the container yard under the tower crane on the other, a quote board |
| south | the transit pads: the freighter's (orange) and the two shuttles' (blue) |
| south-west | the drive in from the ring to the plaza and its great He-3 canister; along it the office on a paved forecourt with two flags, and the car park across from it |

- **Two roads** come in from the ring road: the haul road (from the south-east junction) and the drive (south-west), traffic
  roads joined to the ring as the Meridian Exchange's are.
- **The flights land on the Exchange's own pads.** Its freighter and shuttle lines are pinned to them (`loc.transitPads`).
- **The layout check passes** for both drafts (`helium_plan.py` check): every footprint at least 2 m from every other, 6 m
  off the two turrets, inside loc.r 110, nothing tall under the name sign over the middle.
- **People** walk the plaza, the forecourt and the yard's side of the haul road.

| | |
|---|---|
| ![The works from the plaza: the excavator, the plant, the derrick, the spheres](works.jpg) | ![The bucket wheel at the bank](wheel.jpg) |
| ![The crusher, the refinery, the stacks, the cold boxes](plant.jpg) | ![The spheres and the derrick](tanks.jpg) |
| ![The derrick's floor, stair and pipe rack](derrick.jpg) | ![The filling shed, the yard and the pads](yard.jpg) |

## A: Ledger

![The Exchange with the Ledger](a_aerial.jpg)

A slab 48 by 16 m of ten glass floors between cream fins, on a glazed two-storey podium:
- **its end toward the ring** carries the day's prices on a board 12 by 18 m (live, from the market);
- **its top**: a glazed boardroom cantilevered 7 m over the drive on two struts, a lit crown, and the name on a frame on
  the roof, both faces; about 62 m to the sign's top;
- **the entrance** under a cyan canopy on two posts, the name on its fascia.

| | |
|---|---|
| ![The Ledger from the drive](a_office.jpg) | ![The prices up its end](a_board.jpg) |
| ![From the plaza](a_plaza.jpg) | |

## B: Holder

![The Exchange with the Holder](b_aerial.jpg)

A round glass tower inside the frame of a gas holder:
- **the tower**: glass floors between cream bands, 21 m across, on a round glazed podium;
- **the frame**: twelve cyan columns and five navy ring girders round it, the live ticker wrapped round the frame at 34 m;
- **its top**: a cream cup and a great He-3 sphere 15 m across in cream and gold with its lit band, the red lamp on its
  crown; about 74 m;
- **the entrance** under a cyan canopy on two posts, the name on its fascia.

| | |
|---|---|
| ![The Holder from the drive](b_office.jpg) | ![From the plaza](b_plaza.jpg) |
| ![The sphere and the frame's top](b_crown.jpg) | |

## Draft 2: the works made lively (for B)

![The Exchange with the Holder, draft 2](b2_aerial.jpg)

Asked for after B was liked (December 2026): more going on, vehicles at work, the land-trains being loaded, more
industrial buildings. Everything here is part of the shared site, so it stands round either office; the pictures are B's.

![From above, draft 2 (north at the top)](b2_plan.jpg)

- **The freight siding** (middle south): a concrete apron by the haul road's end with two Prospector rigs parked in
  Meridian's colours, the game's own land-train model. The tank train stands under a loading rack: a pipe bridge off the
  rack from the spheres, its three cyan arms swung out over the tank cars with their spouts down. The container train has a
  staging row of containers beside it.
- **Two reach stackers** (new model) work between the staging row and the yard's end. Each drives up to a slot, lowers its
  boom, takes the container there or sets its own down, backs out and drives round to the other slot. The containers
  really move: a slot it empties stays empty until a stacker brings one back.
- **Two haul trucks** (new model) run a loop in the empty ground west of the plaza. They fill at the bank's toe, drive
  round, and tip their beds onto a new ore stockpile, on a graded haul track.
- **The truck shop** (north of the middle): two tall bays lit inside, a gantry beam, a tyre rack, a third truck up on
  jacks in one bay.
- **The fuel depot** (by the plaza): three cryo tanks on saddles in a bund, their manifold, and a fuelling island under a
  cyan canopy facing the siding.
- **The dispatch tower** beside the siding: a cream stalk in a steel stair frame, a glazed cab on top, aerials, the red lamp.
- **The gatehouse and weighbridge** on the haul road: the Meridian motor pool's gatehouse, a chequered weighbridge plate
  across the inbound lane, the barrier's arm raised.
- **Power:** the substation moved east of the spheres with a bank of three battery containers beside it, and a solar field
  (the game's) north of the radiators.
- **More people** at the dispatch tower's foot, the fuelling island and the siding's west end.

The tower crane moved to the yard's far side to make room for the siding; the two flood masts that stood on the siding's
and the substation's new ground are gone.

| | |
|---|---|
| ![The siding: the rigs, the loading rack, the stackers](b2_siding.jpg) | ![The stackers at the staging row and the yard](b2_stackers.jpg) |
| ![The haul trucks at the stockpile](b2_trucks.jpg) | ![The truck shop](b2_shop.jpg) |
| ![The substation and battery bank](b2_east.jpg) | ![The gatehouse and weighbridge on the haul road](b2_gate.jpg) |
| ![The solar field behind the silos and stacks](b2_solar.jpg) | |

## How it's built

- `tools/blender/build_helium.py` -> `src/assets/helium.glb`:
  - three roots: `helium_site` (everything but the office) and the two offices;
  - the pieces in `helium_kit.py` (on `meridian_kit.py`'s helpers), the plan in `helium_plan.py`.
- `src/settlements.js` buildHeliumHub lays it, `src/world.js` buildMine picks it. It turns the bucket wheel about its axle,
  pumps the drill, and runs ore lumps up the conveyor along the build's `belt` path.
- The stackers and trucks are roots of their own (`helium_stacker`, `helium_truck`: the boom, spreader and bed are pivots).
  The site's `mover` marks give each a closed loop of points, each point driven into forwards or backwards, with a wait
  and what happens there; `slot` marks give the stackers' container slots. The parked rigs are the game's land-train at
  `train` marks, with a box collider per unit.
- Colliders come from the pieces: the bank by a sloped slab under each facet, the spheres by slices, the floors by the
  kit's floor colliders. The lattices (the derrick, the excavator's booms) stay open, as the cranes' do.
- Triangles, before the game's outlines: site 54.5k (48.3k before draft 2), Ledger 2.3k, Holder 14.4k, stacker 1.0k, truck 1.3k.
- Checks:
  - structure audit: nothing floating, nothing through anything; the loose ends are the car park's painted bay lines, the
    posts the game's red lamps sit on and the dispatch tower's aerials;
  - style audit: the unoutlined parts are paint and trim (bands, rails, ribs, gold lines), as meant;
  - places audit (`downs-audit.mjs`, PLACE=mine, draft 2 with B): every ledge rail 20 m or longer rides end to end (29 of
    29); about 6% of the solid surface has no collider within 0.35 m (the lattices, the stackers' moved containers, mostly;
    Meridian's was 9.9%); the floors the feet sink into are the game's own pads, turret plinths and solar field's gravel bed
    where it meets the slope, and a few edge strips.

## To decide

1. **Which office**: B, Holder, is liked.
2. **Draft 2**: as it stands, or changed (more or fewer vehicles, the trains driving in and out on the road instead of
   parked, the mass driver).
3. **When it's picked:** it becomes the Exchange for everyone, and today's code-built one goes.
