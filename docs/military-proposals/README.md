# The military bases: proposals

The next item of `docs/code-vs-blender.md`: the four military bases (Bastion Vostok-9 and Daedalus Citadel, the HQs; the
Vostok-4 Outpost and the Daedalus Forward Post, the small posts), all code-built today: `settlements.js` dressBase (an
octagonal command bunker with a turning radar, Quonset barracks, a lattice searchlight tower, fuel tanks, ammo crates, tank
traps, sandbag nests) and `world.js` buildMilitary (the wall ring, wallB, with a gap at +x, and its gun bastions). The two
factions' bases are the same buildings in two colours.

Two drafts of a kit to replace them, each shown as a whole base in Vostok's colours, as a post in Daedalus's, and piece by
piece. Both keep today's plan: the wall ring (r 95 / 55), the bastions where they stand with the gun at the same height
(11.1 m, so the turret mounts and their aim don't move), the bunker in the middle with its door to +z, the barracks, tower,
fuel and ammo where they are. Both add a **gate** to the wall's gap, which today is just an opening (it keeps a 14 m
way through).

The pictures are Cycles renders with Freestyle ink (`tools/blender/proposals/preview_military.py`), not the game's toon
shader: shapes, sizes and colours are the game's, the shading is softer. The drafts have no colliders or pivots. The turret
on each bastion is a stand-in block (the game's is Bastion, `turret.glb`), the ammo containers are stand-in boxes (the
game's would be the standard cargo container), and the dish, flood masts and flag are left out (the dish is Blender
already; the masts and flag are shared props). The kit is `tools/blender/military_kit.py`, the bases
`tools/blender/proposals/military_base.py`.

## The palette

Both keep to the bases' own: slate and plum armour, concrete, regolith, steel, plum darks. **The faction's colour is one
band a building** (the portal's head, a door frame, a roof edge, a wall's inner face) plus the radar's boom; lit slits and
windows glow. Today's red glow bands round the searchlight cab and bastions go.

## The two drafts

| | A: **Redoubt** (dug in) | B: **Blockhouse** (stands up) |
|---|---|---|
| Idea | Built from the ground it stands on: regolith banked over everything, walls of regolith-filled steel bins. Low, earthen, hard to see. | Precast and poured: concrete blocks, T-wall panels, steel walks. Upright, square, a garrison you see from far off. |
| Command bunker | An octagonal mound of regolith over a concrete roof slab; a concrete portal block driven into its front with the recessed blast door, hazard chevrons, lamps, an apron; an armoured cupola with a lit vision slit in each face, the radar on its cap; masts, vents | A battered concrete block on a chamfered square, slits in its faces, the faction band under the roof slab; a glazed control cab overhanging its base (raked glass, mullions), the radar on its roof; a porch of two fins and a canopy over the blast door |
| Barracks | A ribbed arch (today's Quonset) banked with regolith to 0.6 of its height and over its back; a steel end wall, an airlock vestibule with the door framed in the faction's colour | Two storeys of armoured modules (6 m each), a door and a window to each, a walkway along the front on posts with a rail, a stair up the end; the roof edge is the faction band |
| Wall | Bins two deep and two high (4.4 m), a parapet row on the outside (6.6 m); the walk on the inner row's top, steps up every 24 m; the band on the parapet's inner face; red lamps outside | T-wall panels 1.5 m wide, 7 m tall; a steel catwalk behind at 5.6 m on trestles, its rail; the band across the panels inside; red lamps outside |
| Bastion | Four tiers of bins in a ring round a regolith core, a steel deck with the band round its edge and a rail, the gun's pedestal, a ladder | A cast concrete octagon, lit slits round it, the band under its top, which tapers straight in to the gun's seat (as the ILMB's towers) |
| Gate | Two bin towers, a steel gantry over the way with the band and lamps, a boom barrier, a guard hut | Two battered concrete towers banded at the top, a sliding steel gate parked open on its track, a guard booth under a canopy |
| Searchlight tower | A square steel lattice on concrete piers, braced in X, a railed deck, a cabin with a lit window band, the band on its roof edge, a ladder | A round concrete shaft with lit stair slits, an octagonal glazed cab widening upward, the band round its roof |
| Defences | Steel hedgehogs; nests of regolith bags | Steel hedgehogs; jersey barriers; a double row of dragon's teeth outside the gate |
| Fuel / ammo | Two horizontal tanks on saddles in a U of regolith bank; an earth-covered magazine (a small banked arch with a steel door), its containers in front | Two upright tanks on a concrete bund; containers in a U of T-walls |
| Triangles (drafts) | a base 50.6k, a post 30.5k (the bins are most of it) | a base 23.6k, a post 14.0k |

## A: Redoubt

![A base in Vostok's colours](a_base_aerial.jpg)

| | |
|---|---|
| ![The gate from outside](a_base_gate.jpg) | ![The yard: the bunker's portal between the barracks](a_base_yard.jpg) |
| ![A post in Daedalus's colours](a_post_aerial.jpg) | ![The post's yard](a_post_yard.jpg) |

![A's pieces](a_pieces_all.jpg)

| | |
|---|---|
| ![The command bunker](a_pieces_bunker.jpg) | ![The barracks](a_pieces_barracks.jpg) |
| ![The wall and a bastion, outside](a_pieces_wall_out.jpg) | ![The wall's inner side: the walk and steps](a_pieces_wall_in.jpg) |
| ![The gate](a_pieces_gate.jpg) | ![The searchlight tower](a_pieces_tower.jpg) |
| ![Fuel revetment and magazine](a_pieces_stores.jpg) | |

## B: Blockhouse

![B base in Vostok's colours](b_base_aerial.jpg)

| | |
|---|---|
| ![The gate from outside](b_base_gate.jpg) | ![The yard: the command block's porch](b_base_yard.jpg) |
| ![A post in Daedalus's colours](b_post_aerial.jpg) | ![The post's yard](b_post_yard.jpg) |

![B's pieces](b_pieces_all.jpg)

| | |
|---|---|
| ![The command block](b_pieces_bunker.jpg) | ![The barracks](b_pieces_barracks.jpg) |
| ![The wall and a tower, outside](b_pieces_wall_out.jpg) | ![The wall's inner side: the catwalk](b_pieces_wall_in.jpg) |
| ![The gate](b_pieces_gate.jpg) | ![The searchlight tower](b_pieces_tower.jpg) |
| ![Tank farm and magazine](b_pieces_stores.jpg) | |

## The questions

1. **Which draft:** A, B, or **one per faction**. The factions' blurbs already split this way: Daedalus is "dug into the
   far side" (A, Redoubt), Vostok is "a chain of hard-line military bases" behind "gun walls" (B, Blockhouse). Two kits
   is about twice the building, but it makes the two sides of the war look like two armies rather than two paint jobs.
   **Recommendation: one per faction**, Daedalus A and Vostok B.
2. **The gate:** both drafts close the wall's open gap with a gate, keeping a 14 m way through. Keep it, or leave the gap
   open as today?
3. **The plan:** both keep today's layout. Anything you'd move (the barracks round the yard, the tower, the stores)?

**What stays code either way:** the radar's and searchlight's turning (their heads become Blender pieces the game spins,
as the Kepler hall's hands), the searchlight's beam, the flood masts and flag (shared props), the outer guns' ground mounts
and the restricted zone's wall.
