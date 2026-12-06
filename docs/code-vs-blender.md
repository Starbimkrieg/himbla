# What the game draws: code-built vs Blender (November 2026)

An inventory of every visible object in the game and how it's made: **Blender**, a model built by a Python script in
`tools/blender/` and loaded from `src/assets/*.glb`, or **code**, built at load time from three.js primitives (boxes,
cylinders, lathes) in `src/`. The long-term aim is to move nearly everything in the second group into the first. The
order at the end is a suggestion. Meanwhile, **Blender is the default for any new model or any rework of one's look**, so a
code-built model is ported when it is next refined (the blender skill, "Blender by default"; `tools/claude-hooks.mjs geo`
blocks adding code-built geometry to `src/`). When a model moves, move its row to "Already Blender".

How to read the "build calls" figures: they count the primitive calls in a builder's source (`k.box`, `k.cyl`,
`new THREE.*Geometry` and so on). Many sit in loops, so they measure how much code builds a thing, not how many pieces it
has. They give a rough sense of how big each conversion is.

## Already Blender

| Group | Models (`src/assets`) |
|---|---|
| **Characters** | the courier (`runner.glb`, also pirates, faction troops and the leaders), Dr. Zbornak (`zlab.glb`), every chimera kind (`chimera.glb`), the derby ducks (`duck.glb`), idle poses (`idles.json`) |
| **Vehicles** | civil buggy and patrol car (`rover.glb`), Interceptor, Vostok APC, War-Rig, Phase Skimmer and its redesigns, Light-Bike, hover-car, Moonliner and Prospector land-trains, shuttle-bus and freighter (`ships.glb`) |
| **Industrial kit** | tower crane, container gantry and the standard cargo box (`gantry.glb`, used by every container stack), motor-pool garages, dish stations and dish heads (`dish.glb`, also the heads on masts and roofs) |
| **ILMB** | five of its six wings: Hydroponics, Meridian Labs, Vostok Hangar, Daedalus Relay, the Power Block (`power.glb`), the Kepler Habitat (`habitat.glb`) |
| **Whole places** | the Antimatter Lab and ranch (`zlab.glb`), Chimera Downs (ten `downs-*.glb` kits) |
| **Casino** | the hall and the forecourt kit (`hall.glb`, `lot.glb`), lamp posts, fountains, bouncers, chandeliers, sign frames (`casino.glb`), slot cabinets, the claw machine and its prizes, the blackjack table and chips, Plinko |
| **Items** | the courier's weapons, the salvaged engine and the briefcase (wreck drops), the winch grapple |
| **ILMB core** | the central complex and the fortress wall (two proposals: docs/ilmb-proposals), the skywalks, job terminal (its screens stay canvas), fuel spheres, barracks, vehicle depot, comms mast, inner defence pylons (`ilmb.glb`, `tools/blender/build_ilmb.py`) |
| **ILMB quarters** | Draft A of docs/ilmb-layouts.md: the motor pool (the repair bay rebuilt, its interior: lifts, tool walls, cabinets, benches, tyre rack, parts cage, mezzanine office, bridge crane), passenger terminal, cargo shed, fuel island, tank, pump house, pipe bridge, five shopfronts, three houses, parking bays and lamps (`ilmb.glb`, `tools/blender/ilmb_quarters.py`); the Earth rocket ("Kestrel", picked from two proposals) with its launch gantry and the flat pad (`rocket.glb`, `tools/blender/build_rocket.py`; the exhaust stays code) |
| **Shared fixtures** | the landing pad (a kit the game fits to the ground: decks, drums, treads, rails, plates; its colliders stay code, `landingPad.js` padCols), the transit stop shelter (its sign stays canvas), solar fields (`fixtures.glb`, `tools/blender/build_fixtures.py`) |
| **Defence turret** | every base gun: defence rings and walls, the ILMB's, restricted zones, founded outposts' militia guns, the hometown barracks ("Bastion", picked from two proposals: docs/turret-proposals; `turret.glb`, `tools/blender/build_turret.py`; the code-built one is `?turret=old`) |
| **Small outposts** | all seven kinds and their wrecks (`outposts.glb`, `tools/blender/build_outposts.py` with `outpost_kit.py`): Market Cross, Lattice Camp, Silo Depot, Greenhouse Row, Guyed Relay, Scrap Mountain, the Hulk. The code builders in `outpostDrafts.js` stay as the fallback (`?outpostGlb=0`) |
| **Kepler towns** | the hab domes A and B, Earthrise Hall (the Civic Center's), raised modules, longhouses, stalls, benches, greenhouses, the water tank, tunnels, solar rows, cleared ground and route markers (`kepler.glb`, `tools/blender/build_kepler.py` with `kepler_kit.py`; laid out from `src/keplerLayout.js`, docs/kepler-proposals). Also the domes of your own town, the founded homestead, Meridian's lab dome and the ILMB's family domes. The shops are the ILMB quarter's units; the comms mast, lamps and sign stay code |
| **Military bases** | all four whole (Bastion Vostok-9, Vostok-4 Outpost, Daedalus Citadel, Daedalus Forward Post): command bunker, barracks, motor bay, searchlight tower, fuel and magazine, walls, piers and gun towers, tank traps, pits and barriers, the ring road and paths; Daedalus's in draft A "Redoubt", Vostok's in B "Blockhouse" (`military.glb`, `tools/blender/build_military.py` with `military_kit.py` and `military_plan.py`; docs/military-proposals). The guns, dish, flag, flood masts, containers and the road out are the shared props |
| **Meridian Exchange** | the Halo (the tower in its ring of prices, the trading floor, the roof's comms), the plaza, kiosks, arcaded shops, bazaar, quote boards, the yard's slab and rails, the motor pool's fence and gatehouse (`meridian.glb`, `tools/blender/build_meridian.py` with `meridian_kit.py` and `meridian_plan.py`; docs/meridian-proposals/hub.md). The cranes, gantry, containers, garage, dome and fountain are the shared kits; the tickers, names and quote boards stay canvas |
| **Helium-3 Exchange** | the works (the bank, the bucket-wheel excavator, conveyor, crusher, refinery, stacks, silos, cold boxes, radiators, derrick, Horton spheres, pipe racks, filling shed, canister racks), the plaza and monument, the office "Holder", the reach stackers and haul trucks, the truck shop, fuel depot, dispatch tower, gatehouse, battery bank, the pit stop's slab, loading rack and rails (`helium.glb`, `tools/blender/build_helium.py` with `helium_kit.py` and `helium_plan.py`; docs/helium-proposals). The tower crane, gantry, containers, land-trains, pads, lamps, masts and solar field are the shared kits; the ticker, names and quote boards stay canvas |
| **Pirate places** | the three dens in draft B "Stackyard" (one plan, turned per den), Rustmoon Hold in draft A "Boneyard" (its wrecks banked with regolith) and the camps in B: container hall, shacks, lookouts, the Hold's ring of wrecks and stockade, junk heaps, light strings (`pirate.glb`, `tools/blender/build_pirate.py` with `pirate_kit.py` and `pirate_plan.py`; docs/pirate-proposals). The searchlight's beam, the fires' flicker and the stolen containers are the game's |

## Code-built: places

| Place | What's code | Where | Build calls |
|---|---|---|---|
| **Meridian Exchange** | the trade hall and the warehouses (the rest is Blender) | `settlements.js` tradeHall, warehouse | ~25 |
| **Shackleton Radar Array** | observatory, labs, control centre, cable runs (the four dish stations are Blender) | `settlements.js` dressArray | ~40 |
| **Pirate ruins** (Rustmoon Hold after SPACECOM's finale, the abandoned camps, the clans' ILMB) | container shanties, scrap huts, gutted wreck hulls, scrap, barricades (to be rebuilt from the pirate kit, burnt and broken) | `settlements.js` shanty, wreckHull, buildRuin, dressScrap | ~30 |
| **The Monolith** | the slab and the survey dig: berm, floodlight tripods, scaffold, tents, generator, theodolite | `world.js` buildMonolith; `settlements.js` dressMonolith | ~35 |
| **Lucky Crater Casino, outside the Blender hall** | the giant tumbling die, the upright roulette wheel, the neon avenue, carousel shelters | `casinoWorld.js`, `settlements.js` dressCasinoLot | ~120 |
| **Your town** (Kepler finale) and its eight buildings, the Moon Council chamber set | the council hall, every buildable building (the housing plot's domes are Blender), the chamber's tiers, desks and gavel | `hometown.js`, `chamber.js` | ~90 |
| **Founded outposts** (homestead, field lab and their six modules) | all of it but the homestead's dome (the Kepler kit's) | `storyAssets.js` | part of ~200 |
| **Shared props used in many places** | lamp posts and light pools, floodlight masts, lattice towers, flags, Quonsets, radar heads, searchlights | `world.js`, `settlements.js` | ~90 |

## Code-built: things that move or that you meet

| Object | Where | Build calls |
|---|---|---|
| **Townsfolk** (every resident, passenger and outpost NPC) | `townsfolk.js`: rounded lathed parts baked into one skinned mesh per look | ~20 (a parametric body) |
| **The three chapter bosses**: SPACECOM convoy rig, Daedalus Warden, Vostok Hammer | `storyAssets.js` | part of ~200 |
| **Captain Kade's monster truck** and his gunner's turret | `models.js` makeKadeTruck | ~45 |
| **Chapter and mission props**: relays, generators, the Black Sun reactor, charges, sensor pylons, ballot stands, phase emitters, seismometer, sample tube | `storyAssets.js`, `models.js` makePylon, makeSeismo, makeTube | ~55 |
| **Event props** (each faction's posted jobs) | `events.js` | ~30 |
| **The Spindle's mothership** and extraction pad, **the med-evac craft** and stretcher | `spindle.js`, `medevac.js` | ~40 |
| **SAT-7 "Lantern"** (the satellite), **the Whispering Fissure's** alien gate and shrine, the **Xenoglide skates** on the pedestal | `secrets.js` | ~70 |
| **Cargo crates and loot pickups** (the jar items on the ground) | `models.js` makeCrate, `alchemy.js` makeLoot | ~30 |
| **BOLT**, the tutorial drone | `tutorial.js` | ~10 |
| **Flags and wheels** (waving flags everywhere; spare wheels baked into code vehicles) | `models.js` makeWaveFlag, rWheel | ~10 |

## Should stay code

These are procedural or effects, and Blender would only make them worse or slower:

- the Moon's terrain, craters, rocks and boulders, the Spindle's rock surface, roads, black lakes, glowing crystals;
- the sky, the planets and the sun;
- effects: dust and smoke puffs, sparks, projectiles, meteors, glow halos and light pools, speed lines, the searchlight
  beams;
- text and screens drawn on canvas (signs, price tickers, terminals, the casino's neon), though their frames can be Blender;
- the claw machine's prizes in the tank (instanced from `claw.glb` parts) and the chimeras' assembly (from `chimera.glb`).

## A suggested order

1. ~~**The small outposts**~~: done (November 2026). Their kit (`tools/blender/outpost_kit.py`, the game's Kit ported) and
   contract (`docs/outpost-glb.md`) are the route for the other places' code builders: port call for call, compare the
   gameplay data in the viewer, then refine in Blender.
2. ~~**The ILMB core**~~: done (November 2026), in two proposals for the central complex and wall (docs/ilmb-proposals).
3. ~~**Kepler towns' kit**~~: done (November 2026): both dome remodels, hall A and the three layouts (docs/kepler-proposals).
   The code-built hab dome stays only for the old ILMB great dome (`?ilmbCore=old`); the cabin for the other places using it.
4. ~~**Military bases**~~: done (December 2026): one draft of the kit per faction, A "Redoubt" for Daedalus, B "Blockhouse"
   for Vostok (docs/military-proposals). The code-built wall (`world.js` wallB, bastion) stays only for the old ILMB core.
5. ~~**Pirate dens**~~: done (December 2026): B "Stackyard" for the dens and camps, A "Boneyard" (its wrecks banked with
   regolith) for Rustmoon Hold (docs/pirate-proposals). Left: the ruined Hold, the abandoned camps and the clans' ILMB,
   to be built from the same kit, burnt and broken.
6. ~~**Meridian Exchange**~~: done (December 2026): the hub round the Halo (docs/meridian-proposals/hub.md). Left: the trade
   hall and warehouses. ~~**Helium-3 Exchange**~~: done (December 2026): a Meridian works round the "Holder", with the
   land-trains' pit stop (docs/helium-proposals). Its old code pieces (hortonSphere, conveyor, stack, pipe) stay as Asset
   Row parts.
7. **The bosses and Kade's truck**: vehicles, where Blender shows most against code.
8. **Townsfolk**: a skinned Blender body like the courier's, with the outfit looks as slots.
9. Story and event props, the Monolith dig, the Shackleton buildings, the casino's die and wheel, the Spindle's mothership,
   SAT-7, the hometown and chamber sets. (~~The landing pad~~: done, November 2026, with the ILMB's quarters.)
