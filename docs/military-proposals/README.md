# The military bases: proposals

The next item of `docs/code-vs-blender.md`: the four military bases (Bastion Vostok-9 and Daedalus Citadel, the HQs; the
Vostok-4 Outpost and the Daedalus Forward Post, the small posts), all code-built today: `settlements.js` dressBase (an
octagonal command bunker with a turning radar, Quonset barracks, a lattice searchlight tower, fuel tanks, ammo crates, tank
traps, sandbag nests) and `world.js` buildMilitary (the wall ring, wallB, with a gap at +x, and its gun bastions). The two
factions' bases are the same buildings in two colours.

Two drafts of a kit to replace them, each shown as a whole base in Vostok's colours, as a post in Daedalus's, and piece by
piece. The kit is `tools/blender/military_kit.py`, the bases `tools/blender/proposals/military_base.py`, the renders
`preview_military.py`. The pictures are Cycles renders with Freestyle ink, not the game's toon shader: shapes, sizes and
colours are the game's, the shading is softer. The drafts have no colliders or pivots. The turret on each bastion is a
stand-in block (the game's is Bastion, `turret.glb`), the ammo containers are stand-in boxes (the game's would be the
standard cargo container), and the dish, flood masts and flag are left out (the dish is Blender already; the masts and flag
are shared props); their places are kept clear.

## Revision 2 (asked for after the first round)

- **The guns are centred on their bastions.** Today's game (and the first round) set each gun 1.9 m outboard of its
  bastion's middle (world.js bastion `tx`); now it stands on a seat at the middle, at the same height (11.1 m). The mounts
  move with it.
- **A's walls are no longer bins.** They are cast sintered regolith: battered both faces, cast in 8 m bays, a concrete walk
  on top behind a parapet with embrasures, a regolith glacis banked against the outside. Its bastions are cast drums in a
  glacis, its gate towers cast blocks, its weapons pits cast parapets.
- **The buildings are 1.2 times today's size at a base, 1.15 at a post** (the bunker, barracks, tower, fuel, magazine;
  the post's barracks are built 16 m long instead of 18, so 18.4 m at that scale, to fit between the ring road and the
  wall).
- **A motor bay** in each draft: A's a wide banked arch with roller doors (two bays at a base, one at a post), B's a steel
  shed with a lean-to office (two bays, one at a post); each with an apron and painted bay lines.
- **Paths and a road.** A ring road round the bunker, a road from it out through the gate and 70 m beyond, a drive from the
  motor bay, and a footpath from every other door to the ring. The bunker's door now faces the gate (+x) so the road leaves
  from it.
- **The wall is closed.** Today's wall segments are straight and 92% of their arc long, so by their numbers (world.js
  buildMilitary) each pair stops 3.5 to 4 m apart (worked out from the code, not looked at in the game). The drafts make the wall a true polygon with a pier over each corner.
- **Checks.** Each base is checked as it is built (`military_base.py` prints them): every building's footprint at least
  2 m from every other and from the traps, pits and steps; inside the wall; clear of the ring road; every path and road
  clear of what it doesn't serve; the dish, flag and flood masts' places kept clear. To pass, the plan moved: the barracks
  stand a little further out, the tower at 220 degrees and 78 m (it stood in a barracks' footprint once they grew), the
  fuel and magazine round the yard, the weapons pits to either side of the road near the gate, the dish from (30, 30) to
  (40, 30) and the flag from 70 to 78 m (both off the ring road), the second flood mast round to 152 degrees. All four bases
  pass with no problems. The structure audit and the style audit (the blender skill's) were run on every piece of both
  drafts: what they still report is meant (the guns' barrels and the hedgehogs' tips are free ends; stripes, rails and
  paint have no outline; a painted ring on a rim reads to the audit as a disc), and the faults they found are fixed (the
  radar's feed arm and horn and the searchlight's fork stood clear of what they hold; the radar's slats stood off its curved
  dish; the faction bands were slabs through the roofs they wrap, now hollow; the barracks' walkway posts stopped above the
  ground).

## The palette

Slate and plum armour, concrete, sintered regolith, steel, plum darks. **The faction's colour is one band a building** (the
portal's head, a door frame, a roof edge, a wall's inner face, a bastion's coping) plus the radar's boom; lit slits and
windows glow. Today's red glow bands round the searchlight cab and bastions go.

## The two drafts

| | A: **Redoubt** (dug in) | B: **Blockhouse** (stands up) |
|---|---|---|
| Idea | Built from the ground it stands on: regolith banked over everything, walls cast of sintered regolith behind a glacis. Low, earthen, hard to see. | Precast and poured: concrete blocks, T-wall panels, steel walks. Upright, square, a garrison you see from far off. |
| Command bunker | An octagonal mound of regolith over a concrete roof slab; a concrete portal block with the recessed blast door, chevrons, lamps, an apron; an armoured cupola with a lit slit in each face, the radar on its cap; masts, vents | A battered concrete block on a chamfered square, slits in its faces, the faction band under the roof slab; a glazed control cab overhanging its base, the radar on its roof; a porch of two fins and a canopy over the blast door |
| Barracks | A ribbed arch banked with regolith to 0.6 of its height and over its back; a steel end wall, an airlock vestibule with the door framed in the faction's colour | Two storeys of armoured modules, a door and a window to each, a walkway along the front, a stair up the end; the roof edge is the faction band |
| Motor bay | A wide low arch banked like the barracks, roller doors in its steel end wall, the band over them | A steel shed, roller doors between pilasters, a clerestory, a lean-to office, the band on its fascia |
| Wall | Cast regolith, 6 m to the walk, the parapet to 7.4 m with embrasures; a glacis outside; steps up the inside every 24 m; piers at the corners | T-wall panels 1.5 m wide, 7 m tall; a steel catwalk behind at 5.6 m; concrete columns at the corners |
| Bastion | A cast drum in a glacis, lit slits, the band on its coping, a steel deck and rail, the gun's pedestal at its middle, a ladder | A cast concrete octagon, lit slits, the band under its top, which tapers to the gun's seat at its middle (as the ILMB's towers) |
| Gate | Two cast towers, a steel gantry with the band and lamps, a boom, a guard hut | Two battered concrete towers banded at the top, a sliding gate parked open, a guard booth under a canopy beside the lane |
| Searchlight tower | A square steel lattice, a railed deck, a cabin with a lit window band, the band on its roof edge, a ladder | A round concrete shaft with lit stair slits, a glazed cab widening upward, the band round its roof |
| Defences | Steel hedgehogs; cast weapons pits | Steel hedgehogs; jersey barriers; dragon's teeth outside the gate |
| Fuel / ammo | Two horizontal tanks in a U of regolith bank; an earth-covered magazine, its containers in front | Two upright tanks on a concrete bund; containers in a U of T-walls |
| Triangles (the drafts, stand-in turrets included) | a base 42.7k, a post 26.3k | a base 27.8k, a post 17.3k |

## A: Redoubt

![A base in Vostok's colours](a_base_aerial.jpg)

| | |
|---|---|
| ![The plan from above: the ring road, the road out, the paths](a_base_plan.jpg) | ![The gate from outside](a_base_gate.jpg) |
| ![The yard: the bunker's portal at the head of the road](a_base_yard.jpg) | ![A post in Daedalus's colours](a_post_aerial.jpg) |
| ![The post from above](a_post_plan.jpg) | ![The post's yard](a_post_yard.jpg) |

![A's pieces](a_pieces_all.jpg)

| | |
|---|---|
| ![The command bunker](a_pieces_bunker.jpg) | ![The barracks](a_pieces_barracks.jpg) |
| ![The motor bay](a_pieces_motor.jpg) | ![The searchlight tower](a_pieces_tower.jpg) |
| ![The wall, a pier and a bastion, outside](a_pieces_wall_out.jpg) | ![The wall's inner side: the walk and steps](a_pieces_wall_in.jpg) |
| ![A bastion from above: the gun at its middle](a_pieces_bastion_top.jpg) | ![The gate](a_pieces_gate.jpg) |
| ![Fuel revetment and magazine](a_pieces_stores.jpg) | |

## B: Blockhouse

![B base in Vostok's colours](b_base_aerial.jpg)

| | |
|---|---|
| ![The plan from above](b_base_plan.jpg) | ![The gate from outside](b_base_gate.jpg) |
| ![The yard: the command block's porch at the head of the road](b_base_yard.jpg) | ![A post in Daedalus's colours](b_post_aerial.jpg) |
| ![The post from above](b_post_plan.jpg) | ![The post's yard](b_post_yard.jpg) |

![B's pieces](b_pieces_all.jpg)

| | |
|---|---|
| ![The command block](b_pieces_bunker.jpg) | ![The barracks](b_pieces_barracks.jpg) |
| ![The motor bay](b_pieces_motor.jpg) | ![The searchlight tower](b_pieces_tower.jpg) |
| ![The wall, a column and a tower, outside](b_pieces_wall_out.jpg) | ![The wall's inner side: the catwalk](b_pieces_wall_in.jpg) |
| ![A tower from above: the gun at its middle](b_pieces_bastion_top.jpg) | ![The gate](b_pieces_gate.jpg) |
| ![Tank farm and magazine](b_pieces_stores.jpg) | |

## The questions

1. **Which draft:** A, B, or **one per faction**. The factions' blurbs already split this way: Daedalus is "dug into the
   far side" (A, Redoubt), Vostok is "a chain of hard-line military bases" behind "gun walls" (B, Blockhouse). Two kits
   is about twice the building, but it makes the two sides of the war look like two armies rather than two paint jobs.
   **Recommendation: one per faction**, Daedalus A and Vostok B.
2. **The gate:** both drafts close the wall's open gap with a gate, keeping a 14 m way through. Keep it, or leave the gap
   open as today?
3. **The plan:** the revised one above (the bunker facing the gate, the ring road and paths, the moved tower, stores, pits,
   dish, flag and mast). Anything you'd move?

**What stays code either way:** the radar's and searchlight's turning (their heads become Blender pieces the game spins,
as the Kepler hall's hands), the searchlight's beam, the flood masts and flag (shared props), the outer guns' ground mounts
and the restricted zone's wall. The road through the gate would be the game's road strip (traffic.js), as the Civic
Center's avenue.
