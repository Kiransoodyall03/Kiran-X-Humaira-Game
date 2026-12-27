# Common ring buildings: part measurements

Build reference for [COMMON_BUILDINGS_DESIGN](COMMON_BUILDINGS_DESIGN.md), which explains the choices. **Built** in changed form (27 December 2026): the scripts in `scenes/world/city/_build/` are the truth now, see [COMMON_RING_DRESSING](COMMON_RING_DRESSING.md). The fixes from the review are already in these tables.

- Metres, Godot axes: x right, y up, **z towards the front**. Origin bottom centre. "r" values are radius.
- **Timber** and **thatch** are the finished house's two sheets in `assets/env/city_house_small/`; the band names are theirs. **Goods** is one new small sheet for cloth, clay, basketwork, grain, meat, salt and iron.
- `MAT_city_mat` is the thatch sheet with the under-eave darkening switched off.
- Triangle counts are estimates; the last number is a limit.

## Storehouse
Scene: `storehouse` · about 6,950 triangles, stop at 7,500

| Part | Shape and place | Material |
|---|---|---|
| Axes and fit | Origin bottom centre. Front with the hatch is +Z, a gable end. Wall faces stand 0.10 m inside the collision box, so guard boards and board tails can show without leaving it. Nothing between y 0.05 and 2.15 is more than 0.10 m outside the 5 x 4 box. | none |
| Posts, 10 | Round, 8-sided, y -0.10 to 0.92, radius 0.15 at the foot and 0.12 at the head, crook 0.015. Front and back rows: x -2.20, -0.75, 0.75, 2.20 at z ±1.72. Middle row: x ±2.20 at z 0. | Timber, round band |
| Rat guard boards, 10 | One on each post head, 0.60 (x) x 0.06 (y) x 0.52 (z), y 0.92-0.98, corners knocked off, each turned up to 4 degrees. They stick out 0.18 m past the post head in x and 0.14 in z. Outer edges reach x 2.50 and z 1.98, about 0.1 m past the wall, so they show from the side. | Timber, wall-board bands; the grey one where possible |
| Floor beams, 3 | Logs along x, radius 0.10, centre y 1.08, x ±2.55, at z -1.72, 0, +1.72. Six cut ends show on the sides. | Timber, round band, end-grain discs |
| Floor edge | One slab x ±2.46, y 1.16-1.21, z ±1.96. A 0.06 m lip shows below the wall. | Timber, wall-board band |
| Beam lashings, 6 | Rope X, 0.05 wide, over each beam end and post head at x ±2.20. | Timber, rope band |
| Plank walls | 11 rows of horizontal boards, each 0.2345 high and 0.06 thick, y 1.20 to 3.78. Outer faces x ±2.40 and z ±1.90, neighbours stepped 0-0.015. Odd rows: front and back boards run to x ±2.55 and side boards stop at z ±1.84. Even rows: side boards run to z ±2.05 and front and back boards stop at x ±2.34. Tail lengths vary by 0.03. 50 boards, because the front is split by the hatch in rows 2-7. The top row ends inside the thatch (underside at x 2.40 is y 3.735). | Timber, wall-board bands 0-5, grain sideways |
| Wall staves, 4 | Upright poles radius 0.05, y 1.16-3.70. One in the middle of each side wall (x ±2.44, z 0), two on the back (x ±0.75, z -1.94). | Timber, round band |
| Hatch opening | x ±0.42, y 1.435-2.84, 1.40 tall. Squared jambs 0.12 x 0.12 at x ±0.48, y 1.21-3.08, front face z 1.94. A dark panel sits behind it at z 1.86, always present. | Jambs: timber round band. Panel: soot band, near-black half |
| Hatch (its own small mesh, the one swapped part) | 4 upright lift-out boards, each 0.205 wide and 0.04 thick, y 1.44-2.83, front face z 1.92, tops uneven by 0.02. Bar pole radius 0.03 at y 2.15, z 1.97, x ±0.62, through two rope loops at x ±0.48. Five cords hang from the bar at x -0.30 to 0.30, 0.18-0.42 long, 2-4 knots each. Three notched wood strips 0.03 x 0.14 x 0.01 are tied among them. | Boards: the paler door band. Bar: round band. Cords: rope band |
| Stowed ladder | One notched log lying sideways across the two middle front posts: 1.90 long (x ±0.95), 0.20 tall, 0.14 deep, centre y 0.62, z 1.86-2.00, 5 cut steps facing out. Two rope loops at x ±0.75. | Timber, round band; loops rope band |
| Reed screens under the floor, 4 | Front and back: outer face z ±1.65, x ±2.05. Sides: outer face x ±2.10, z ±1.60. 0.05 thick, y 0 to 0.55 with ragged tops (0.03), so a dark slot of about 0.43 m stays open under the beams. Two poles radius 0.025 on each, at y 0.15 and 0.42. | Thatch, gable band (the shader already darkens it, because it is low and inside the small-house wall box). Poles: timber, round band |
| Thatch shell | Outer surface follows the collision slope from (x 3.2, y 3.6) to (0, 6.2), 4.123 m long. 5 courses of 0.825, same step profile as the small house, but 0.40 thick instead of 0.30. Half length along z: 2.50 at the eave, 2.90 at the ridge. Lowest eave edge about y 3.29 (3.25 with jitter). 24 stations. | Thatch: field_a, field_b, cut |
| Ridge roll and bark | Straw roll radius 0.12, centre y 6.09, z ±2.88. Bark: 4 overlapping sheets, 0.04 thick, z ±2.92, folded 0.50 down each slope, top at y 6.25. Four holding poles radius 0.03 at 0.18 and 0.40 down each slope, four rope ties. | Roll: thatch. The rest: timber bark, round and rope bands |
| Gable boards, both ends | 16 upright split boards about 0.30 wide, outer face z ±1.88, from y 3.70 up into the thatch (underside is y 5.685 at the centre). Tie pole radius 0.055 at y 3.78, z ±1.94, x ±2.30. Batten radius 0.028 at y 4.75, x ±1.05. No opening. | Timber, wall-board and round bands |
| Roof pole ends and edge poles | Ridge pole radius 0.06 at (0, 5.59) to z ±2.70. Purlins radius 0.055 at (±1.50, 4.40) to z ±2.60. Wall plates radius 0.06 at (±2.36, 3.69) to z ±2.30. Edge poles radius 0.045 from (±2.90, 3.28, z ±2.40) to (±0.04, 5.60, z ±2.76), never crossing above the roof. 5 rafter tips a side under the eave. | Timber, round band |
| Trampled ground | Earth pad x ±2.80, z ±2.30, y +0.04 around the posts down to -0.02 at the edge. | Timber, earth band |
| Straw tufts | 20 tufts on the two eaves, 0.04-0.07 long. | Thatch |

## Long house
Scene: `house_long` · about 12,950 triangles, stop at 13,500

| Part | Shape and place | Material |
|---|---|---|
| Axes and fit | Origin bottom centre. Both long sides (+X and -X) are the same, because each one is the street side for three of the six copies. Wall faces x ±2.50, z ±5.00, y 0-2.60. Nothing between y 0.05 and 2.15 is more than 0.10 m outside. | none |
| Door position (look only, moved from the grey box) | Both doors centred at z -0.50, opening z -0.95 to -0.05. The grey-box door at z +2 is fully hidden behind a stall on 4 of the 6 houses. The new position is clear on all 6. | none |
| Thatch shell | Follows the collision slope from (x 3.0, y 2.6) to (0, 4.8), 3.720 m long. 4 courses of 0.930, same step profile as the small house, 0.30 thick. Half length along z: 5.32 at the eave, 5.46 at the ridge, never past 5.49, because the next roof starts at 5.50. Lowest eave edge about y 2.36 (2.32 with jitter). Ridge ends +0.03, middle -0.05. 50 stations. | Thatch: field_a, field_b, cut |
| Straw ridge | Roll radius 0.12, centre y 4.70, z ±5.44. Over it 4 straw mats, each 2.84 long, 0.05 thick, 0.15 overlap, z ±5.46, folded 0.42 down each slope, top about y 4.87. Holding poles radius 0.03 at 0.12 and 0.34 down each slope, two lengths per line meeting unevenly near the middle. 11 rope ties about 1.0 m apart. | Mats: thatch, side band (stalks lengthwise, drawn but unused so far). Poles and ties: timber, round and rope bands |
| Posts, 18 | y -0.10 to 2.60, 10% taper, crook 0.015. Corners radius 0.08 at (±2.45, ±4.95). Each long side at x ±2.46: z -4.02, -2.38, 1.66, 3.30 radius 0.065; door posts z -1.02 and 0.02 radius 0.075. One in each gable at x 0, z ±4.95. | Timber, round band |
| Plank skirt | 4 rows of sideways split boards, each 0.235 high and 0.04 thick, y -0.10 to 0.84, outer face x ±2.49, neighbours stepped up to 0.012. Joints behind posts. Each long side has pieces z -4.98 to -2.38, -2.38 to -1.02, 0.02 to 1.66, 1.66 to 4.98. Two pieces per row on each gable. 48 boards. | Timber, wall-board bands, grain sideways |
| Grass wall | Two lapped tiers: y 0.78-1.76 (face x ±2.47) and y 1.70-2.60 (face x ±2.49), lower edges ragged by 0.03, columns about 0.30 wide. Same tiers on the gable ends. Stops at the door posts. | Thatch, gable band |
| Wall rails | Radius 0.03, wobble 0.015, x ±2.53. y 0.86 (hides the board and grass seam), 1.73 (hides the lap), 2.25 (runs across above the door). The lower two stop at the door posts. The gables have only the lower two. | Timber, round band |
| Lashings, 32 | Rope X where each long-side post crosses the 0.86 and 1.73 rails. None on the top rail, which is in shadow under the eave. | Timber, rope band |
| Doors, 2 | Small-house door narrowed: 4 boards, leaf 0.87 wide (z -0.935 to -0.065), y 0.16-1.82, front face 0.07 behind the wall face. Two battens, threshold log y -0.10 to 0.16 worn 0.03 in the middle, lintel pole radius 0.07 at y 1.86, pivot stubs, rope pull at y 1.00. Boards above to y 2.60. | Leaf: the paler door band. Frame: round band |
| Work window, one on each long side | Centre z -3.20, y 1.46, 1.40 wide x 0.48 tall, between the posts at -4.02 and -2.38. Dark panel at x ±2.505, four frame poles radius 0.025, 9 uneven upright slats radius 0.018. It sits on the grass, so no hole is cut. | Panel: soot band. Frame and slats: round band |
| Small window and shutter, one on each long side | Window centre z +2.48, y 1.46, 0.50 x 0.40, same as the small house. A board 0.54 x 0.46 x 0.03 on two rope loops hangs over its +z half, outer face x ±2.59. | Timber: soot, round, wall-board and rope bands |
| Gables | Grass from y 2.57 into the thatch (underside at the centre is y 4.43), two tiers lapped at y 3.35, face z ±4.97. Tie pole radius 0.055 at y 2.58, x ±2.40, z ±5.03. Batten y 3.35, x ±1.30. Smoke opening like the small house: base 0.50 at y 3.78, top y 4.08. | Grass: thatch gable band. The rest: timber, round and soot bands |
| Roof pole ends and edge poles | Ridge pole radius 0.06 at (0, 4.34) to z ±5.30. Purlins radius 0.055 at (±1.35, 3.37) to z ±5.28. Wall plates radius 0.06 at (±2.45, 2.56) to z ±5.20. Edge poles radius 0.045 from (±2.75, 2.38, z ±5.24) to (±0.04, 4.37, z ±5.36). 11 rafter tips a side. Nothing past z 5.40. | Timber, round band |
| Earth pad and tufts | Pad ring y +0.05 at the wall to -0.02 at 0.30 m out. 40 straw tufts along the eaves. | Timber earth band; thatch |
| Hanging props (separate small meshes, optional) | Hung from the eave between y 1.90 and 2.34, x 2.56 to 2.80, above her head: tied millet or hemp bundles 0.12 across and 0.40 long; two dried gourds on a cord; one undyed cloth strip 0.30 wide over a pole. | Bundles: thatch side band. Pole and cord: timber. The cloth and gourds need a colour the sheets don't have; see materials |

## Market stall
Scene: `market_stall` · about 2,450 triangles

| Part | Shape and place | Material |
|---|---|---|
| Axes and front | Origin bottom centre. Front is local +x (the 3 m side), width runs along z. The back (-x) stands flush against a long house wall in all nine places, so only the front and the two ends are ever seen. Leave the back plain. | n/a |
| Posts x4 | Same places as the grey box: x ±0.90, z ±1.40. Radius 0.055 at the foot, 0.045 at the top. y -0.10 to 2.36. Crook up to 0.025. Six-sided, 3 segments. | timber: round |
| Top rails x2 | Along z, z ±1.58, radius 0.04, centre y 2.40, at x +0.90 and -0.90. Ends uneven by 0.05. | timber: round |
| Rafter poles x4 | Along x from -0.95 to +1.07, radius 0.03, centre y 2.47, at z -1.35, -0.45, 0.45, 1.35. Their back 0.45 m disappears into the long house's eave thatch. | timber: round |
| Reed-mat awning | x -0.52 to +1.06, z ±1.54, 0.03 thick, top y 2.545 ±0.015, sagging up to 0.06 between rafters and tilted about 3 degrees down towards the street (nobody can reach it). Front lip folds down 0.16 to about y 2.38, ragged ±0.03. A second mat under it shows 0.06 at one end. | thatch sheet: gable band, stalks along x, through the new MAT_city_mat |
| Straw fringe | 12 small tufts on the front lip, 0.04-0.07 long, as on the houses. | thatch: cut |
| Plank bed | Five split planks along z, each about 0.36 wide, 0.05 thick, 3.0 long with ends uneven by 0.04. x -0.90 to +0.96, top y 0.50. | timber: pale door band x2, wall-board bands x3 |
| Bed supports | Three bearers along x, radius 0.05, centre y 0.40, at z -1.34, 0, 1.34 (outer two lashed to the posts). Two log stubs at (±0.85, z 0), radius 0.07, y -0.05 to 0.35. Front edge pole along z at x 0.94, y 0.42, radius 0.04. | timber: round, end grain |
| Skirt mat | x 0.98, y 0.04 to 0.47, z -1.40 to +0.35, 0.02 thick. It stops short on purpose. | thatch: side band |
| Seller's mat | x -0.85 to 0.00, z ±1.30, y 0.50 to 0.53. A vendor sits here, or stands with the head at about y 2.1. | thatch: side band |
| Goods pole | Along z, z ±1.45, x 0.80, centre y 2.16, radius 0.03, lashed inside the front posts. All hung goods hang from it. | timber: round |
| Lashings | 10 rope crosses: 4 at the post tops, 4 at bed height, 2 at the goods pole. Same part as the house. | timber: rope |
| Tower's measure | On cloth stalls only: a notched stick 0.30 long, 0.03 wide, hung on the front post at z +1.40, y 1.10 to 1.40, with a 0.10 undyed tie. One stick is one cloth-width. | timber: round; goods: hemp |
| Mud collars | A low earth ring at each post, radius 0.14, 0.05 high. | timber: earth |
| Goods halves: the rule | Each stall takes two halves, each 1.40 m along z and set at z -0.72 and +0.72. Laid goods sit in x 0.05 to 0.97, y 0.50 to about 1.00, so the invisible solid box looks full. Hung goods sit at y 1.15 to 2.13. At most 450 triangles each. Keep each half's origin at ground level so the shader's muddy-foot darkening stays right. | goods sheet, some timber |
| POTS: jars half / bowls half | Jars: 3 round-shouldered jars, 0.42 wide, 0.50 high, in straw rings. Bowls: 2 stacks of bowls 0.18 wide and 0.35 high, 4 stemmed dishes 0.18 wide and 0.14 high, 2 small jars 0.16 wide. | goods: clay; thatch: side |
| CLOTH: rolls half / hung half | Rolls: 10 rolls, each 0.30 wide and 0.14 thick, in a 4-3-2-1 pile, one with a loose tail. Hung: 5 strips 0.30 wide, from y 2.13 to about 1.15, order red, plain, red, plain, red. | goods: red, hemp |
| FOOD: grain half / fish half | Grain: 3 open baskets 0.42 wide, 0.30 high, heaped to y 0.95, with a flat levelling stick. Fish: 8 dried fish 0.22 long on the goods pole, one flat basket 0.60 wide with roots and greens. | goods: weave, grain, fish, greens |
| BUTCHER: hung half / block half | Hung: 3 cuts about 0.30 x 0.45 x 0.16 on wooden hooks, bottoms at y 1.55. Block: log 0.42 wide, 0.36 high, one blade, one joint on a leaf. | goods: meat, iron; timber: end grain |
| SALT: cups half / heap half | Cups: 12 pale cups 0.09 wide, 0.10 high, round-bottomed, standing in a straw-filled tray 0.90 x 0.60. Heap: white heap 0.55 wide, 0.25 high on a mat, a shell scoop, and one large basket packed with cups. | goods: salt, clay, weave |
| BASKETS: trays half / mats half | Trays: 3 round trays 0.55 wide hung from the pole, 5 nested baskets 0.40 wide. Mats: 4 rolled mats standing 0.90 high (top y 1.40), 0.16 thick, and 3 rope coils. | goods: weave; thatch: side; timber: rope |
| MENDED TOOLS: handles half / mending half | Handles: 6 hoe, spade and sickle handles 1.35 to 1.50 long, leaning on the goods pole, tops near y 2.0, wooden blades with a thin iron edge. Mending: a worn whetstone in a trough, 3 cracked pots bound with cord, 2 knives. | timber: round; goods: iron, clay |
| Standard basket, on every stall | Round, 0.36 wide, 0.30 high, on the bed at x 0.75, z 0. The same mesh as in the tower's window. | goods: weave, grain |
| Trader's stall (W1, cloth) | As the other cloth stall, plus a closed chest 0.60 x 0.35 x 0.35 at the back of the mat and a mat drawn half across the -z half. The iron bar the trader sells is never on show. | timber: boards; thatch: side |
| Empty state (after the story's midpoint) | Goods and skirt mat gone. A mat rolled along the front edge and upturned baskets reaching about y 1.0, so the solid counter still looks filled. | thatch: side; goods: weave |

## Workshop
Scene: `workshop_flat_roof` · about 6,100 triangles

| Part | Shape and place | Material |
|---|---|---|
| Envelope and front | 6.0 x 2.2 x 6.0. Origin bottom centre. Door on +x. Deck top y 2.20. Below the deck nothing sticks out past ±3.10. | n/a |
| Posts x12 | Centres at (±2.90, ±2.90), (±2.90, ±1.00), (±1.00, ±2.90). That gives bays of 1.90, 2.00, 1.90. Radius 0.085 at the foot, 0.07 at the top, y -0.10 to 1.86, crook 0.02. | timber: round |
| Beams | Along x at z -2.90, -1.00, 1.00, 2.90. Radius 0.07, centre y 1.90 (1.83 to 1.97), ends at x ±3.08. The two inner beams are only 0.35 m stubs at each end. | timber: round, end grain |
| Joists | Along z, 11 of them, 0.57 apart from x -2.85 to +2.85. Radius 0.055, centre y 2.02 (1.965 to 2.075), ends at z ±3.08, uneven by 0.02. Outer two full length, the rest 0.30 m stubs. | timber: round, end grain |
| Bark layer | y 2.075 to 2.115. Only a rim 0.35 wide around the edge, ragged, hanging 0.03-0.06 past the planks. It says how the shed below stays dry. | timber: bark |
| Deck planks | 22 rows along x, each about 0.27 wide, two lengths per row with staggered joints: 44 planks. y 2.12 to 2.20, top uneven by at most 0.01. Ends at x ±2.97 to 3.03, sides at z ±3.00. They must meet the bridge planks and ramps flush. | timber: two thirds pale door band, one third wall-board bands |
| Board walls | Vertical split boards 0.16-0.25 wide, y -0.10 to 1.55, tops uneven by 0.04, outer face at ±2.86. Four sides, open only at the door bay. | timber: boards |
| Dark gap | A soot panel at ±2.72, y 1.50 to 1.86, all round. Seen between wall top (1.55) and beam (1.83). | timber: soot |
| Wall rails | Radius 0.03, centre at ±3.01, y 0.55 and 1.30, full length, stopping at the door posts. | timber: round |
| Doorway | Middle bay of +x, z ±1.00 on post centres, 1.83 clear. Recess from x 2.90 back to 2.35, y 0.06 to 1.83, dark back panel, board cheeks. | timber: soot, boards, earth |
| Workbench | Only in the woodworker's scene. Split log across the doorway: x 2.45 to 2.95, z ±0.90, top y 0.50, on two stubs. It fills the opening so she meets a bench, not an invisible wall. | timber: door band, end grain |
| Rolled door mat | Roll radius 0.09, z ±0.90, centre y 1.72, tied under the beam at x 2.92. | thatch: side |
| Drying rail | The four back posts (x -2.90; z -2.90, -1.00, 1.00, 2.90) carry on and end in a natural fork at uneven heights, y 3.48 to 3.70. One bar of radius 0.035 per outer bay rests in the forks at about y 3.35, 0.25-0.40 below the tips. A rope at y 2.75 holds a second row of goods. The middle 2 m stays open for the drop into the back alley. Never leave a bay empty. Part of the four trade scenes, not of the shared building. | timber: round |
| Lashings | 24 rope crosses: 12 where posts meet beams, 12 on the upper wall rail. 8 smaller ones on the drying rail. | timber: rope |
| Earth foot | House earth ring: y +0.05 at the wall down to -0.02 at 0.30 out. | timber: earth |
| Where deck goods may lie | Only two patches: x -2.90 to -1.40, z -2.85 to -1.15 and z 1.15 to 2.85. Everything else stays bare. Flat things up to 0.03 thick anywhere in the patch; standing things only in the last 0.45 m (x under -2.45). Hung goods end at y 2.30 or higher. | n/a |
| Trade kit: WEAVER | Rail: 4 strips 0.30 wide, 1.05 long, red and plain, and one plain sheet sewn from 4 widths (1.20 x 1.00). Deck: two red strips 1.5 long laid flat with stones on the corners. Door: low loom set sideways, 1.10 along z, 0.50 deep, 0.70 high, with red cloth half done. | goods: red, hemp; timber: round |
| Trade kit: BASKET AND MAT MAKER | Rail: 3 mats 0.90 wide folded over the bar. Deck: 3 round trays 0.55 wide, a bundle of split canes 1.5 long. Door: half-made basket 0.45 wide with its ribs standing up, canes soaking in a jar. | thatch: side; goods: weave, clay |
| Trade kit: WOODWORKER | Rail: 7 hoe and spade blanks 1.0-1.2 long leaning on the bar. Deck: 5 planks stacked 1.5 x 0.6 x 0.25 at the back edge. Door: chopping block, adze, shavings, 3 half-shaped spades leaning inside the recess. | timber: door band, end grain; goods: iron |
| Trade kit: POTTER | Rail: two shelf boards 1.8 x 0.25 at y 2.55 and 3.05 with 9 unfired pots. Deck: 8 pots in a row at x -2.70. Door: grey-brown clay heap 0.8 wide, 0.4 high, a paddle, a pot on a turning mat. | goods: clay; timber: earth, boards |
| Doorway rule | Each trade puts one thing in the doorway and leaves about 0.5 m open at one side as a dark gap. | - |

## Market tower
Scene: new piece · about 9,300 triangles

| Part | Shape and place | Material |
|---|---|---|
| Place and front | East wedge local (2.5, 0, 116), no turn, front to +z (the ring street and market). It stands between E_Store_2 and the head of the market street. | n/a |
| Overall | Shaft 3.0 x 3.0. Floor top 3.88. Rail top 4.72. Eave 5.90, ridge 7.80 on the collision plane, bark top about 7.96, curls to 8.50. Storehouse ridge is 6.2, long house 4.8. | n/a |
| Corner posts x4 | Centres (±1.38, ±1.38), radius 0.12 at the foot, 0.095 at the top, y -0.10 to 6.00, crook 0.02. Eight-sided, 4 segments. | timber: round |
| Side posts x2 | Centres (±1.41, z 0), radius 0.085, y -0.10 to 3.80, bare above the booth. | timber: round |
| Board walls, foot only | The measuring booth: upright split boards y -0.10 to 2.12, outer face ±1.40, 0.16-0.25 wide, about 12 per side. Above y 2.12 there are no walls. | timber: boards |
| Wall rails | Three rows, y 0.55, 1.30, 2.09, radius 0.03, centre ±1.51. They stop at the window and door posts. The 2.09 rail caps the boards. | timber: round |
| Lashings | Rope crosses at the rails y 0.55 and 2.09, at the brace crossings and under the gallery beams. | timber: rope |
| Measuring window (front) | Posts at (±0.80, 1.41), radius 0.075. Opening x ±0.725, y 0.80 to 2.05, recess back to z 0.90, dark. Bench plank x ±0.73, z 0.95 to 1.48, top y 0.80, boards below it. | timber: door band, boards, soot |
| The measures | Balance: beam 0.60 long, radius 0.02, hung at (-0.30, y 1.90), two trays 0.18 wide at y 1.50. Two baskets 0.36 wide, 0.30 high at x 0.12 and 0.50, one filled 0.05 lower. Five stone cylinders 0.04 to 0.09 high in a row. One iron plate 0.40 long, 0.07 wide in the middle, 0.115 at the ends. One notched rod 1.50 long leaning in the corner. | goods: weave, grain, iron; timber: round, end grain |
| Back door | The house's door leaf and frame, reused: leaf 0.98 wide, 1.66 high, centred at x 0 on the -z side. It faces the storehouses, not the crowd. | timber: door |
| Gallery beams | Three along z at x -1.25, 0, 1.25, radius 0.08, centre y 3.74, ends at z ±1.95. | timber: round, end grain |
| Gallery floor | 13 planks along x, x ±1.80, z ±1.90, y 3.82 to 3.88. | timber: door and board bands |
| Gallery rail | 8 short posts radius 0.035 at x ±1.72, z ±1.82 and the middle of each side, y 3.80 to 4.72. Bars radius 0.03 at y 4.25 and 4.68. Reed mats 2.4 wide, y 3.92 to 4.62, tied to the front and both ends; the back stays open. | timber: round; thatch: side |
| Open gap | y 4.72 to about 5.68, open on all sides. Keep it empty except for posts and drum: this gap is what makes it read as a tower. | n/a |
| Drum | Barrel 0.60 long along x, 0.42 at the widest, centre (0, 5.15, 0.40), hung by rope from the tie beams. | timber: round, rope; goods: hemp for the skins |
| Roof timbers | Two wall plates along x at z ±1.38, centre y 6.06, radius 0.075, x ±2.05. Two tie beams along z at x ±1.38, y 5.95, radius 0.06, z ±1.65. Ridge, purlin and verge pole ends as on the house. | timber: round, end grain |
| Thatch | Ridge along x, eaves over front and back. Slope runs from (z 2.10, y 5.90) to (z 0, y 7.80): 2.83 long, 42 degrees. Four courses of 0.708. Thickness 0.30 hangs below the slope; lowest edge about y 5.68. Length x ±2.15 at the eave, ±2.55 at the ridge, so the gables lean out like the houses'. | thatch: field, cut (the existing material) |
| Gable grass x2 | Triangle at x ±1.42, base y 6.10 (z ±1.35) to apex y 7.35, with one pole across its foot. | thatch: gable |
| Ridge | Straw roll radius 0.10, four bark sheets each 1.36 long with 0.12 overlap (x ±2.54), 0.46 down each side, 4 poles, 4 rope ties. Same recipe as the house. | thatch; timber: bark, round, rope |
| Ridge curls x2 | Bent-vine curl, 1.25 turns, 0.50 across, 0.09 thick, tied at x ±2.30, y 7.92. Loop centre (±2.50, 8.24), top y 8.50, rolling outward. They lie in the x-y plane, so the street sees them from the side. | timber: round |
| Cloth strip (open sign) | Undyed cloth. One cloth-width, 0.30 wide, hung from the front rail at x +1.15, z 1.88, y 4.62 down to 2.30, above her head. | goods: hemp |
| Crossed braces | Between the bare posts, y 2.15 to 3.65 on all four sides: poles of radius 0.04, tied where they cross. Two crossing pairs on the sides with a middle post, one pair front and back. | timber: round, rope |

## Trades: butcher, potter, weaver, salt seller
Scene: props only · about 260 triangles

| Part | Shape and place | Material |
|---|---|---|
| BUTCHER | Stall W3 at east wedge (6, 144), with the hung half and the block half. Plus one extra cut on the pole with a 0.10 undyed tie, set apart from the rest: the share. | goods: meat, iron, hemp; timber: end grain |
| POTTER, workshop | Roof_Yard with the potter kit, turned so the door faces the yard. | goods: clay; timber |
| POTTER, firing mound | At west wedge (7.5, 0, 104.5), in the yard. Low dome 1.8 wide, 0.55 high, of straw under smeared earth, 5 pot shoulders showing, cold or barely smoking, never glowing; scorched ground 2.6 wide around it. About 260 triangles. | thatch: side; timber: earth, soot; goods: clay |
| POTTER, selling | Stalls E1 (14, 134) and W2 (6, 139). | see stall |
| WEAVER, workshop | Roof_A at west wedge (-11, 110) with the weaver kit. | goods: red, hemp |
| WEAVER, selling | Stalls E0 (14, 129) and W1 (6, 134), the two brightest spots near the tower. | see stall |
| SALT SELLER | Stall W0 at (6, 129), nearest the tower, with the cups half and the heap half. No building, because salt arrives ready-made from the coast. | goods: salt, clay, weave |

## Palisade and corner post
Scene: `palisade_run_4m`, `palisade_corner` · about 810 triangles

| Part | Shape and place | Material |
|---|---|---|
| Boards | 16 boards, each 0.22-0.28 wide (0.25 average) and 0.07 thick, from x -2.02 to +2.02. Bottom y -0.10. Shoulders at y 2.78-2.86, off-centre points at y 2.94-3.08. The board line is slightly skewed in plan: centre z = -0.03 * x, so z is +0.06 at x -2 and -0.06 at x +2. Depth jitter ±0.012. | Timber sheet, the six wall-board bands |
| Posts | 3 per run at x -1.33, 0, +1.33, centred on the skewed board line. Radius 0.085, 7-sided, y -0.10 to 3.20 / 3.32 / 3.24, tops cut at a slant, crook ±0.02. Spacing across a joint is 1.0-1.3 m on the normal rows. | Timber sheet, round band |
| Top rails, both faces | Radius 0.055, centre 0.09 m off the board line, x ±1.98, y 2.58 at the left end rising to 2.66 at the right, wobble ±0.015. Notched over each post. Furthest point is z ±0.205. | Timber sheet, round band |
| Low rails, both faces | Radius 0.035, centre 0.095 m off the board line, x ±1.98, y 0.76 to 0.84. | Timber sheet, round band |
| Lashings | 12 rope bands: one slanting band per post, per rail, per face. 0.05 wide, 0.02 thick, ends sunk into the boards. | Timber sheet, rope band |
| Mud foot | A low wedge on both faces: y 0.10 at the boards down to y 0.00 at z ±0.20. It must not go past ±0.20: the bank fence stands flush with the bank's edge and the mud would hang in the air. | Timber sheet, earth band |
| Corner post (separate mesh) | One trunk with bark on, 12-sided. Radius 0.30 at y -0.15 narrowing to 0.26 at y 3.42, a waist of radius 0.21 from y 3.42 to 3.52, then a blunt head of radius 0.27 to y 3.80, cut flat and slightly slanted. Rope wraps at y 0.80, 2.62 and in the waist. Mud mound radius 0.46, height 0.10. Both fence rows end at its centre, so it hides their ends. About 330 triangles. | Timber sheet: bark, rope, earth and end-grain bands |

## Closed gate
Scene: `gate_closed` · about 1,180 triangles

| Part | Shape and place | Material |
|---|---|---|
| Posts | 2 hewn posts, section 0.50 (x) by 0.46 (z) with 0.10 chamfers, centred at x ±2.25, from y -0.20. Above y 3.0 they narrow to 0.42 x 0.40. Left top at y 5.05, right top at y 5.30, both cut at a slant. Flat outer faces at x ±2.50 meet the fence ends exactly. | Timber sheet: board bands on the facets, end grain on top |
| Paired beams | 2 logs, radius 0.13, at y 4.20, z ±0.27, notched into the posts. x ±2.62, so they stick out no more than 0.15 m past a post. | Timber sheet, round band |
| Boarded breastwork | 14 upright boards, 0.28 wide and 0.07 thick, x ±1.98, z 0, y 3.90 to points at 4.55-4.85. Clamped between the beams. | Timber sheet, the six wall-board bands |
| Door leaves | 2 leaves, x 0.01 to 1.98 on each side, y 0.08 to 3.88, z ±0.035. Each has 8 boards about 0.245 wide with bottoms uneven by 0.02. | Timber sheet, the darker wall-board bands (not the pale one: pale planks mean 'you can stand here') |
| Battens (uphill face, -Z) | 3 per leaf, 1.90 x 0.16 x 0.08, at y 0.55, 2.05 and 3.45, z -0.035 to -0.115. | Timber sheet, round band |
| Bar and hooks (uphill face) | Squared bar 3.10 x 0.16 x 0.13 at y 1.20, z -0.115 to -0.245. 4 carved hooks 0.14 wide and 0.34 tall at x ±0.55 and ±1.35. | Timber sheet, round band |
| Handles (uphill face) | 2 long carved handles, 0.50 tall, 0.07 wide, standing 0.07 off the boards, at x ±0.22, y 1.50-2.00. | Timber sheet, round band |
| Pivots, sockets and threshold | Pivot stubs radius 0.06 at x ±1.92, top and bottom. Socket blocks 0.28 x 0.12 x 0.28 at the foot. Half-buried threshold log x ±2.0, z ±0.12, y -0.10 to 0.08. | Timber sheet, round band |
| Lashings and mud | 4 rope crossings where beams meet posts, band 0.10 wide. Mud mound at each post, radius 0.42, height 0.12. | Timber sheet, rope and earth bands |

## Bridge
Scene: `bridge_6m` · about 1,130 triangles

| Part | Shape and place | Material |
|---|---|---|
| Deck planks | 24 planks across the bridge, each 0.22-0.28 wide (0.25 average) and 0.07 thick, x -3.0 to +3.0. Tops at y 0 to -0.015. Ends uneven between z ±1.96 and ±2.06. | Timber sheet, pale door band |
| Carrying logs | 4 logs along x, radius 0.11, centre y -0.18, z ±0.52 and ±1.55, x ±3.05 so the ends sit in the banks. Lowest point y -0.29. | Timber sheet, round band |
| Kerb logs | 2 logs, radius 0.06, centre y 0.05, z ±1.90, x ±2.95. | Timber sheet, round band |
| Rail posts | 3 per side at x -2.70, 0.05 and 2.70, z ±1.92, radius 0.06, y -0.30 to 1.05 (middle one 1.12). | Timber sheet, round band and end grain |
| Rails | Centre y 0.90, z ±1.90, radius 0.05. North rail: one pole, x ±2.95, sagging 0.03. South rail: two poles overlapping 0.35 m around x +0.6, tied twice. | Timber sheet, round and rope bands |
| Bank posts | 4 posts half buried in the bank faces, radius 0.15, centre x ±3.02, z ±1.35, y -2.80 to -0.45. They stick out 0.13 m from the bank. | Timber sheet, round band |
| Cross logs | One per bank, radius 0.10, centre x ±2.96, y -0.39, z ±1.90. Headroom under them is 2.2 m. | Timber sheet, round band |

## Roof plank and trestle
Scene: `roof_plank_2m` · about 235 triangles

| Part | Shape and place | Material |
|---|---|---|
| Planks | 8 planks along z, each about 0.25 wide and 0.06 thick, x ±1.0, y -0.06 to 0. Ends uneven between z ±0.96 and ±1.03. Two real gaps of 0.02; the other joints are painted. | Timber sheet, pale door band |
| Carrying poles | 2 poles along x, radius 0.065, centre y -0.125, z ±0.70, x ±1.25. In the river row, neighbouring poles lie side by side and are tied. The two pieces between the workshops are turned 90 degrees so their poles span the gap and rest on the workshop beams. | Timber sheet, round band |
| Lashings | 4 rope bands, 0.05 wide, at x ±0.90 on both poles. | Timber sheet, rope band |
| Trestle (new small scene, looks only) | 2 legs radius 0.07, y -0.10 to 1.94, at z ±0.80 with feet splayed 0.06. Cross log radius 0.075, centre y 1.935, z ±1.0, just under the poles. One slanting brace radius 0.035. Place one at each river bank edge: wedge positions x -3.15 and +3.15, y 0, z 94. About 150 triangles each. | Timber sheet, round and rope bands |

## Ramps
Scene: `roof_ramp`, `river_ramp` · about 690 triangles

| Part | Shape and place | Material |
|---|---|---|
| Shared walking line | s is the distance up the slope. Roof ramp: y = 0.4027 s, z = -0.9153 s, s from 0 to 5.46, rising 2.2 m over 5.0 m. River ramp: y = 0.4104 s, z = -0.9119 s, s from 0 to 6.58, rising 2.7 m over 6.0 m. Both 2.0 m wide. Both match the tops of the existing boxes. | - |
| Tread boards | Short split boards laid across the poles, each 2.0 long, 0.25 wide and 0.06 thick, tops 0 to 0.01 below the walking line, ends uneven by up to 0.05. (Long planks were dropped: no source shows wide boards this long being split.) | Timber sheet, pale door band |
| Cross-sticks | Radius 0.025, x ±0.92, standing 0.03 above the walking line, one every second board, 0.50 m apart. 12 on the roof ramp, 14 on the river ramp. | Timber sheet, round band |
| Carrying poles | 2 poles, radius 0.065, x ±0.80, 0.125 below the walking line, full length. | Timber sheet, round band |
| Legs | 2 pairs at x ±0.80, radius 0.06, each pair with one cross tie. Roof ramp: z -1.6 and -3.4. River ramp: z -1.9 and -3.9. They reach from the ground to the carrying poles. | Timber sheet, round band |
| Foot log and lashings | Half-buried log radius 0.08, x ±1.0, z +0.05, top at y 0.02. 6 rope bands at the poles and legs. | Timber sheet, round and rope bands |

## Lamp post
Scene: `lantern_post` · about 690 triangles

| Part | Shape and place | Material |
|---|---|---|
| Post | 8-sided, radius 0.085 at the foot to 0.075 at the top, y -0.10 to 2.42, crook ±0.02, so it stays inside the 0.2 m box. | Timber sheet, round band |
| Shelf and braces | 2 split boards side by side, together 0.44 (x) by 0.42 (z), y 2.40-2.45. 2 braces radius 0.025 from the post at y 2.05 to the shelf at x ±0.18. Rope wrap at y 2.05. | Timber sheet, board, round and rope bands |
| Clay bed | Disc radius 0.19, y 2.45-2.48. | Timber sheet, earth band |
| Hooded pot | 12-sided. Foot radius 0.09 at y 2.48, widest 0.225 at the rim (y 2.64), walls 0.025 thick, raised band 0.02 at the rim. The hood covers the back and sides and closes at y 2.92. Its mouth faces -Z, 0.30 wide and 0.22 high. Overall 0.45 wide, 0.44 tall. | Timber sheet: earth band outside, soot band inside |
| Fire | 5 split sticks 0.28 long poking out to z -0.27. Ember mound radius 0.10 at y 2.62. 3 solid flame tongues, 0.10-0.18 tall. | Sticks: timber sheet. Embers and flames: a small new glowing material, no texture |
| Spare fuel | 9 split sticks 0.40 long in a bundle of radius 0.06, tied to the back of the post (+Z), y 1.15-1.55, with two rope ties. Reaches z +0.20. | Timber sheet, board and rope bands |
| Foot and cinders | Mud mound radius 0.22, height 0.06. Low patch of cinders, radius 0.35, height 0.01, centred at z -0.35. | Timber sheet, earth and soot bands |
| Light (a node in the lamp scene, not part of the mesh) | SpotLight3D at (0, 2.60, -0.20), pointing down and 25 degrees towards -Z, spot angle 38, range 6.5, warm orange, shadows off. On flat ground it lights a patch from about 0.6 m behind the light to 5.1 m in front, about 4.5 m wide. | - |

## Firewood stack
Scene: `crate_1m` · about 645 triangles

| Part | Shape and place | Material |
|---|---|---|
| Split logs | 6 layers of 0.155 each, from y 0 to 0.93. 5 split logs per layer, each 0.17-0.19 wide, at -0.41, -0.205, 0, 0.205 and 0.41. Odd layers run along x, even layers along z. Ends uneven between ±0.47 and ±0.52. | Timber sheet: round and bark bands, end-grain discs on the ends |
| Dark core | Box 0.80 x 0.88 x 0.80, centred, y 0.02-0.90, so no daylight shows through. | Timber sheet, soot band |
| Lid | 4 planks 0.25 wide and 0.07 thick, y 0.93 to 1.00, along x, ends between ±0.50 and ±0.53. | Timber sheet, pale door band |
| Rope ties | 2 bands over the lid and down the ±Z sides, at x ±0.33. 0.05 wide, 0.02 thick. | Timber sheet, rope band |
| Notched step log | 0.16 wide, 0.10 thick at the steps and 0.04 in the notches, upright on the +Z face at x +0.10, y 0 to 1.06, z 0.50-0.60. Steps at y 0.33 and 0.66. | Timber sheet, round band and end grain |
