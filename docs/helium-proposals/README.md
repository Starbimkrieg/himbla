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

## How it's built

- `tools/blender/build_helium.py` -> `src/assets/helium.glb`:
  - three roots: `helium_site` (everything but the office) and the two offices;
  - the pieces in `helium_kit.py` (on `meridian_kit.py`'s helpers), the plan in `helium_plan.py`.
- `src/settlements.js` buildHeliumHub lays it, `src/world.js` buildMine picks it. It turns the bucket wheel about its axle,
  pumps the drill, and runs ore lumps up the conveyor along the build's `belt` path.
- Colliders come from the pieces: the bank by a sloped slab under each facet, the spheres by slices, the floors by the
  kit's floor colliders. The lattices (the derrick, the excavator's booms) stay open, as the cranes' do.
- Triangles, before the game's outlines: site 48.3k, Ledger 2.3k, Holder 14.4k.
- Checks:
  - structure audit: nothing floating, nothing through anything; the loose ends are the car park's painted bay lines and
    the posts the game's red lamps sit on;
  - style audit: the unoutlined parts are paint and trim (bands, rails, ribs, gold lines), as meant;
  - places audit (`downs-audit.mjs`, PLACE=mine): every ledge rail 20 m or longer rides end to end (22 of 22); about 4% of
    the solid surface has no collider within 0.35 m (the lattices, mostly; Meridian's was 9.9%); the floors the feet sink
    into are the game's own pads and turret plinths and a few edge strips.

## To decide

1. **Which office**: A, Ledger, or B, Holder.
2. **The layout**: as it stands, or moved about.
3. **When it's picked:** it becomes the Exchange for everyone, and today's code-built one goes.
