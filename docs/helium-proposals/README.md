# The Helium-3 Exchange: a Meridian works round its office

**Picked (December 2026): B's works with draft 2 and the pit stop, round A's office, the "Ledger". It is the Exchange
for everyone now** (`world.js` buildMine always builds `settlements.js` buildHeliumHub); the code-built Exchange and the
`?helium=` switch are gone, and so is B's office, the round "Holder" (its pictures below are the record; its kit is in
the git history). The Ledger stands 9 m further out along the drive than in draft A, clear of the stackers' yard, its far
end 117 m out (as the shuttle pads'). The Asset Row's HELIUM-3 EXCHANGE is this one.

| ![The Exchange as built, from above](final_aerial.jpg) | ![The Ledger from the drive](final_office.jpg) |
|---|---|

The brief (December 2026): the Helium-3 Exchange should be more of an industrial area, still in Meridian's style, with a
large office as the main building, a standout piece that isn't in the middle.

The Exchange was code-built (`settlements.js` buildHelium): an excavator on a heap, a conveyor, a derrick, four spheres,
a trading hall with a ticker and a tower crane, spread thinly round the middle. This proposal rebuilt it in Blender:
- today's pieces made whole and in Meridian's colours (cream and white, cyan trim, navy boards, gold lines; the machines in
  hazard yellow, as the Exchange's cranes);
- more of the works: the crusher house, the refinery hall, stacks, ore silos, cold boxes, a radiator field, a substation,
  pipe racks, the filling shed and canister racks, a container yard;
- the office in two drafts, both standing beside the drive in, off to the south-west.

**These pictures are the game itself**, not renders. `helium.glb` is built in Blender and the game lays it out, then stands
its own models at the build's marks: the tower crane, the containers, the transit pads, lamps, flood masts and flags.

It was seen with `?helium=a` (Ledger) or `?helium=b` (Holder) while it was a proposal; now it is simply the Exchange.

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

- **The freight siding**, since replaced by the pit stop below: two Prospector rigs parked on an apron by the haul road's
  end, the tank train under a loading rack, the container train beside a staging row.
- **Two reach stackers** (new model), now in a yard of their own (below). Each drives up to a slot, lowers its boom, takes
  the container there or sets its own down, backs out and drives on. The containers really move: a slot it empties stays
  empty until a stacker brings one back.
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

The two flood masts that stood on the siding's and the substation's new ground are gone.

## The pit stop: land-trains in and out

![The pit stop from above (north at the top)](pit_plan.jpg)

Asked for after draft 2 (December 2026): real land-trains driving in and out instead of parked rigs, a pit stop where they
are loaded and unloaded. The parked rigs are gone; the trains are the road network's own.

- **The circuit:** a Prospector bound for the Exchange leaves the ring at the haul road's junction (from either way round
  the ring, or straight off the Tranquility road) and drives one way: in along the haul road, left into the **north bay**,
  round the **dispatch tower** at the west end, back east through the **south bay**, right onto the haul road and out to
  the ring. A concrete slab under both bays, a yellow line down each side of each.
- **The north bay, Helium-3:** the train stops under the loading rack, an arm over each trailer. Over each tank car the
  arm swings down, fills it a while (8 s) and swings back up.
- **The south bay, containers:** a gantry crane (the Meridian yard's) runs on rails over the bay and a row of three slots
  beside it. For each container trailer it lifts the box off, sets it in an empty slot, takes a full slot's box and sets
  that on the trailer, so the train leaves with a different container from the one it came with. Idle, it moves a box along
  its row now and then.
- **The train waits** at each bay till its machines are done, then drives on; a second train queues behind it. (Only while
  you are near: away from the Exchange nothing waits.)
- **Who comes:** every Prospector whose trip ends at the Exchange (the Vostok supply train still uses the ring stop), and
  four of the Exchange's own, two per road out of it (Tranquility, Shackleton), in Meridian's colours, running there and
  back. One starts in the pit.
- **Moved to make room:** the stackers have a yard of their own west of the gantry (three slots, one loop both drive half a
  round apart, so they never meet where it crosses itself); the container yard, smaller, and its tower crane stand further
  out along the haul road; the ship's pad 5 m south, a bus pad 4 m east.

| | |
|---|---|
| ![A train under the loading rack, its arms down](pit_north.jpg) | ![The gantry lifting a container off](pit_gantry.jpg) |
| ![Round the dispatch tower](pit_turn.jpg) | ![The stackers' yard](pit_stackers.jpg) |

| | |
|---|---|
| ![The siding as draft 2 had it (since replaced by the pit stop)](b2_siding.jpg) | ![The stackers at draft 2's staging row](b2_stackers.jpg) |
| ![The haul trucks at the stockpile](b2_trucks.jpg) | ![The truck shop](b2_shop.jpg) |
| ![The substation and battery bank](b2_east.jpg) | ![The gatehouse and weighbridge on the haul road](b2_gate.jpg) |
| ![The solar field behind the silos and stacks](b2_solar.jpg) | |

## How it's built

- `tools/blender/build_helium.py` -> `src/assets/helium.glb`:
  - three roots: `helium_site` (everything but the office) and the two offices;
  - the pieces in `helium_kit.py` (on `meridian_kit.py`'s helpers), the plan in `helium_plan.py`.
- `src/settlements.js` buildHeliumHub lays it, `src/world.js` buildMine picks it. It turns the bucket wheel about its axle,
  pumps the drill, and runs ore lumps up the conveyor along the build's `belt` path.
- The pit (`pit` mark: its circuit, stops and the trailers' spacing) is one road piece the traffic joins to the haul
  road's ring junction (`traffic.js` pitLane, pitStops); `settlements.js` pitWorks swings the arms (`arm` pivots) and
  drives the gantry (`gantry` mark), and holds a train at a stop till they're done. The cargo trailer's container is a
  `box` pivot (`build_landtrain.py`) the game hides while the gantry holds it.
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

## Decided

1. **The office:** B, Holder; then A, Ledger, in its place (the building wanted all along).
2. **Draft 2 with the pit stop**, as it stands.
3. **Shipped** (December 2026): it is the Exchange for everyone; the code-built one is gone.
