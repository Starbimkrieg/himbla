# The pirate dens: proposals

The next item of `docs/code-vs-blender.md`. Rustmoon's places are all code-built today:
- the three dens: Scrapjaw Gulch, Blackrock Den and Gloom Harbor;
- Rustmoon Hold, the clans' seat;
- the unmarked camps across the dark side.

Two builders draw them (`settlements.js` buildDen, buildPirateCamp):
- **A den** is 14 shanties at random spots (half are a container with a sloped plate, half a box under a plate roof) and
  three junk heaps. A gutted wreck hull (a capsule with rib hoops) lies at (0, -40), with a lattice lookout tower and its
  searchlight at (-30, 30) and a green light string on a 48 m ring.
- **The Hold** is the same, with five wreck hulls laid round a 78 m ring.
- **A camp** is five shelters (prism tents and shanties) round a fire pit.

Two drafts of a kit to replace them, each shown as a den, as the Hold, as a camp and piece by piece:
- The kit is `tools/blender/pirate_kit.py`. The places are built by `tools/blender/proposals/pirate_den.py` and rendered
  by `preview_pirate.py`.
- The pictures are Cycles renders with Freestyle ink, not the game's toon shader: shapes, sizes and colours are the game's,
  the shading is softer.
- **They are sunlit.** The dens are on the dark side, where the game shows them by their own lights; the renders light
  them so the shapes and colours can be judged.
- The drafts have no colliders or pivots.
- The stolen cargo stands in as plain boxes; in the game it would be the standard cargo container.
- The fires and the searchlight's beam are the game's effects, drawn here as a glowing cone and the bare lamp.

## What both keep

**The spots the game builds on:**
- **at a den:** the flag at (20, 20), the signal pylon you destroy to shut the den down at (24, 24), and the six heat lamps
  on a ring at 60 m;
- **at a camp:** the flag at the middle, the fire at (0, 8), the pylon at (0, 18) and the three lamps on a 14 m ring.

**The pieces they share:**
- the lookout at (-30, 30) with the turning searchlight (the military bases' light);
- junk heaps;
- burn barrels;
- the green and cyan light string round the yard;
- the stolen cargo in the yard.

**The clan's mark** is a green jaw, teeth above and below: painted on the shacks, lit over the hall and the gates. **No
wood:** everything is plate, girders, containers or inflatable fabric.

**The plan:** one plan for the three dens (the game would turn or mirror it per den, as today's seeds vary them), with the
hall at the back of a yard and the shacks round it facing in. Each set is checked as it is built:
- every footprint at least 2 m from every other;
- the kept spots clear;
- the light string's poles and wires clear of what they pass.

All six sets pass with no problems.

**Audits:** the structure and style audits (the blender skill's) were run on the pieces of both drafts and on each set.
What they still report is meant:
- the bars stuck in the junk heaps and the wrecks' banks are free ends;
- the ladders' grab rails stand above the roof edges;
- the stand-in cargo stacks leave a gap between boxes;
- paint, glow and details have no outline.

## The two drafts

| | A: **Boneyard** (lives in its wrecks) | B: **Stackyard** (lives in its loot) |
|---|---|---|
| Idea | The clans live in the ships they brought down. Hull plating, ribs, hatches and portholes; low, grey, scarred. | The clans live in the containers they stole. Boxes in every faded livery, stacked, cut open and lived in; bright and crowded. |
| Hall | A 40 m bulk freighter lying in the yard, banked with regolith (a drift round its bow), its flank torn open from the ground to 10 m. Ribs bared across the gap, torn plate hanging over it. Inside, a deck, three container rooms with a railed gallery and a stair, and the clan's lit jaw hung from the shell. A wheelhouse with a lit window band, a mast and a dish on its back; three engine bells at the stern. A plate awning on posts out over the yard, with lights under its edge. | A U of boxes round a yard: four three high across the back, two two high down each side. A railed grating catwalk round the U at the first floor, with two stairs down. A door or a lit window cut in every box's yard face. The chief's plate hut on the roof, under the clan's lit jaw on a girder frame, with a beacon mast. |
| Shacks | Plate shacks in four sizes. Hull plating on girder corners, a mono-pitch steel roof falling to the back, patches of other plate. A ship's oval hatch for a door, a lit porthole, a scrubber stack, a whip antenna with a lamp. An awning on two posts over most doors; the jaw painted on a side; barrels. | Container shacks. A door and a lit window cut in the front, a steel awning on posts, rust and patch paint, the jaw on an end, a whip antenna. Three kinds: a plain box, a box with a second laid across its roof (overhanging, with a ladder), a box with a plate hut on its roof behind a rail. |
| Lookout | A freighter's wheelhouse (raked lit windows) on a 15 m girder trestle, X-braced. A railed deck round it, a ladder up one face, the searchlight on the roof, a beacon mast, the jaw lit on the roof's edge. | Three boxes stood on end, each turned a quarter from the one below (18 m). A railed grating deck on top with the searchlight and a beacon mast, a caged ladder, guy wires to three anchors. |
| The Hold's ring | Five wrecks laid round the 78 m ring, three with their wheelhouses, banked with regolith along their flanks. Plate stockade between three pairs of them (sheets of mixed colour on girder posts, ragged tops, spikes); two gaps left as gates, lamps at each side. | A wall of boxes two high on 27 straight runs. Three gatehouses, each a 40 ft box carried across an 8 m opening on two stacked pairs, with lit windows, the jaw lit over the opening, lamps, and plate panels either side. |
| Camp | Five shelters round the fire: a crashed lander's cabin (lived in, a porch for its hatch, portholes, a broken leg), three plate lean-tos, a plate shack. | Five shelters round the fire: three inflatable tunnel shelters with box airlocks, two container shacks. |
| Triangles (the stand-in cargo included) | a den 35.1k, the Hold 57.0k, a camp 5.3k | a den 29.9k, the Hold 40.1k, a camp 6.0k |

## Picked (December 2026)

**Built** (December 2026): `tools/blender/build_pirate.py` -> `src/assets/pirate.glb`, B for the three dens and the camps, A
for Rustmoon Hold, on this plan (`tools/blender/pirate_plan.py`), with colliders. Two things the proposals didn't show:
- **The dens are turned per den.** One plan serves all three, turned by `locations.js` DEN_YAW, with their flag, heat
  lamps and pylon.
- **The game's own effects:** the searchlight's beam, the fires' flicker and the stolen cargo as the standard container.

1. **A mix:** B for the three dens and the camps, A for Rustmoon Hold.
2. **The ruin and the clans' ILMB** (`buildRuin`, `dressScrap`): built later from the picked pieces, burnt and broken.
   These are Rustmoon Hold after SPACECOM's finale, the abandoned camps and the ILMB the clans take over.
3. **The lookouts' heights stay as drawn.** Today's lookout deck is at 18 m. A's deck is at 15 m, with the light at about
   18 m; B's deck is at 18 m.

**A's revision: berms.** The wrecks lay on the ground like dropped cans. Each now sits in a bank of dug regolith
(`wreck_berm`), darker than the weathered ground as tracks are:
- **The ring's wrecks:** about 3.8 m up both flanks, rising and falling along the hull and tapering out before the
  stockade and gates.
- **The hall:** about 3.9 m, heaped into a drift round its bow where it ploughed in, and open at its torn flank.

Scrap is half buried in the banks, with bars sticking out as in the junk heaps. With the banks the footprints grew, so to
keep 2 m between footprints:
- in the Hold, two shacks moved in from the ring and a heap moved;
- in the dens, a shack and the stash moved (B's too, as the plan is shared).

The A Hold is now 57.0k triangles (it was 44.6k) and an A den 35.1k.

## A: Boneyard

![A den](a_den_aerial.jpg)

| | |
|---|---|
| ![The den from above](a_den_plan.jpg) | ![The yard: the hall at its head](a_den_yard.jpg) |
| ![The lookout](a_den_lookout.jpg) | ![Rustmoon Hold](a_hold_aerial.jpg) |
| ![The Hold from above](a_hold_plan.jpg) | ![A gate in the Hold's ring](a_hold_gate.jpg) |
| ![A camp](a_camp_aerial.jpg) | ![The camp's fire](a_camp_close.jpg) |

![A's pieces](a_pieces_all.jpg)

| | |
|---|---|
| ![The hall](a_pieces_hall.jpg) | ![Inside the hall](a_pieces_hall_in.jpg) |
| ![Plate shacks](a_pieces_shacks.jpg) | ![The lookout](a_pieces_lookout.jpg) |
| ![A wreck of the Hold's ring and its stockade](a_pieces_wall.jpg) | ![The lander's cabin, a lean-to and the fire](a_pieces_camp.jpg) |

## B: Stackyard

![B den](b_den_aerial.jpg)

| | |
|---|---|
| ![The den from above](b_den_plan.jpg) | ![The yard: the hall at its head](b_den_yard.jpg) |
| ![The lookout](b_den_lookout.jpg) | ![Rustmoon Hold](b_hold_aerial.jpg) |
| ![The Hold from above](b_hold_plan.jpg) | ![A gatehouse in the Hold's ring](b_hold_gate.jpg) |
| ![A camp](b_camp_aerial.jpg) | ![The camp's fire](b_camp_close.jpg) |

![B's pieces](b_pieces_all.jpg)

| | |
|---|---|
| ![The hall](b_pieces_hall.jpg) | ![Under the catwalk](b_pieces_hall_in.jpg) |
| ![Container shacks](b_pieces_shacks.jpg) | ![The lookout](b_pieces_lookout.jpg) |
| ![A run of the Hold's wall and a gatehouse](b_pieces_wall.jpg) | ![Inflatable shelters and the fire](b_pieces_camp.jpg) |
