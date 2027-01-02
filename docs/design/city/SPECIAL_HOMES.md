# Special homes of the Common ring: design round 1

Owner: P (Kiran) · Date: 2027-01-02 · Status: exploration, waiting for Kiran's look. Humaira hasn't been asked yet. **Nothing here is built.**

One home for every named person who has a door, with the trade attached. The owners are in [TOWNSPEOPLE_ROUND1](TOWNSPEOPLE_ROUND1.md), the gang in [GANG](GANG.md).

**Kiran's decision:** these homes **replace** ordinary houses and sheds. Streets, bridges and guard routes stay where they are, and the ring stays cramped.

**Marks:** **[A]** attested, the page was opened. **[S]** only a search summary. **[R]** in the repo. Everything else, including every use and story, is **invented**. Plots were checked on paper in 2D from the saved layout. **Nothing was run in Godot.** Positions are wedge (u, r): E and W are the two wedges, +r is outward.

![All sixteen in one row](townspeople/homes_row.png)
All sixteen in grey, 20 m scale, seen from the street side. Top row: butcher, stable, cattle, cloth trader, dues-keeper, woodworker, mother, porter. Bottom row: child's den, storyteller, abstainer, widow, dyer, fisher, brewer, gang.

## 1. Rules for every home
1. **Readable without text.** From 20 m the roofline shows the trade, from 8 m the goods, from 2 m the owner's private trouble.
2. **Three layers.** Something breaks the roofline, one big working thing stands at eye height, and waste lies on the ground.
3. **Homes stay closed; workshops are open-sided,** so the trade shows with no interiors to build. The model is a 6th-century cattle building with a gable roof and no outer walls, standing among houses, sheds and leafy brushwood fences [A: [Kuroimine](https://online.bunka.go.jp/heritages/detail/216059)]. Squeezing all of that onto one plot is ours.
4. **Collision stays as it is today** wherever something rests on the house. Looks-only pieces stay within 0.7 m of a wall or above 3.3 m.
5. **No red** except dyed cloth above 3.3 m.
6. **The gang's sign is on the door bar:** its own bar with a dark cord loop means paid, empty brackets mean dropped, a thick homemade bar with no loop means refuses.

**Shell or new.** "Shell" keeps today's building, its name, its household and its collision, and covers it with new walls, eave pieces and roof pieces. Only the **butchery, stable, cattle house and storyteller's front** are new buildings. If a covered shell still looks like an ordinary house in the sketches, give it its own building.

## 2. The sixteen plots

| # | Home | Building | Where and size | Doors | Nearest guard line | Narrowest way in |
|---|---|---|---|---|---|---|
| 1 | Wakachi, **butcher** | Shell `E_HouseLong_01`. New butchery replaces `E_LeanTo4x3_01`, `E_StackBig_02`, `E_LeanTo3x4_01`, `E_FirewoodSteps_02` | House E (3.25, 149), 5×10. Butchery E (−3.3, 147.9), 4×5.4 | Street and passage | 23 m | 4.0 m |
| 2 | Hazuna, **stable** | Shell `W_HouseSmallTall_00`. New stable replaces `W_HouseSmallSide_00`, `W_LeanTo3x4_00`, `W_StackSmall_01`, `W_CrackShed_01`, `W_ShedLow3x2_14`, `W_LoftOpen_01`, `W_FirewoodSteps_00` | House W (28.9, 123.5), 6×5. Stable W (31.6, 132), 4.5×9 | Turned to face the yard | 2.5 m | 2.8 m |
| 3 | Hanagi, **cattle** | New house and byre replaces `E_HouseSmallGrass_00`, `E_ShedLow3x2_00`, `E_StackSmall_03`, `E_CrackShed_04` | E (27.3, 146), 5.6×5.4 | To the lane | 23 m | 2.2 m |
| 4 | Tamoto, **cloth trader** | Shell `E_HouseLong_00` | E (3.4, 133.6), 5×10 | Behind her stall, and the back | 7.8 m | 3.9 m |
| 5 | Nawate, **dues-keeper** | Keep `E_HouseMidCorner_00`; redress `E_ShedLow3x2_09` | E (14.8, 111), 7×5.5. Shed E (12.2, 114.9), 3×2 | Two | 4.8 m | 2.8 m |
| 6 | Masame, **woodworker** | Keep `E_HouseMidLean_00`; redress `E_Storehouse_05` | E (−24, 128.5), about 9.3×6. Store E (−29.1, 137), 5×4 | Two | 6.8 m | 2.7 m |
| 7 | Machi, **guardian's mother** | Keep `E_HouseMidHood_00`; redress `E_ShedLow3x2_12` | E (−6, 128.5), 7×6. Shelter E (−4.7, 124.3), 3×2 | To the ring street | 2.8 m | 2.8 m |
| 8 | Ninai, **porter** | Shell `W_HouseSmall_00`; redress `W_GourdShelf_02` | W (10.5, 130), 6×5 | Outward | 7.2 m | 2.8 m |
| 9 | Komori, **child's den** | Shell `W_ShedLow3x2_16`, `W_StackSmall_00` | W (8.4, 133.9), 3×2 | Hidden behind the porter's | 12.7 m | 2.8 m |
| 10 | Mukashi, **storyteller** | New front replaces `W_LeanTo3x4_03`; `W_StackSmallB_00` and `W_CrackShed_00` go | W (10.8, 124.3), 5.6×3.4 | All open, to the ring street | 2.6 m | 2.8 m |
| 11 | Nagori, **abstainer** | Shell `E_HouseSmallLow_00` | E (25.1, 152.6), 6×5 | To the ditch | 30 m | 2.0 m |
| 12 | Okibi, **bone reader** | Shell `E_HouseSmallGrass_03`; redress `E_ShedLow3x2_11`, `E_CrackShed_03` | E (−24.7, 110.6), 6×5 | To the shrine | 1.4 m, through the fence | 2.8 m |
| 13 | Somegi, **dyer** | Shell `W_HouseSmallTall_01`; redress `W_LeanTo4x3_10`, `W_LeanTo3x4_12` | W (−23, 108.4), 6×5. Vats W (−25.2, 113.2), 4×3 | To the centre | 11.4 m | 2.5 m |
| 14 | Migiwa, **fisher** | Shell `W_RiverHouse_00` | W (−3.5, 127.8), 4×4 on posts | Away from the river | 5.8 m | 2.8 m |
| 15 | Kamebe, **brewer**, cut first | Shell `E_HouseSmallOld_02`; redress `E_GourdShelf_03` | E (23.8, 113.3), 6×5 | To the lane | 1.7 m | 2.8 m |
| 16 | **The gang** | Shell `E_HouseSmallSide_00`, `E_ShedLow3x2_15`, `E_ShedLow3x2_10`; keep `E_StackSmallB_01` | E (−9.3, 147.7), 6×5 | Lane and back gap | 23 m | 3.9 m |

Every building exists in `layout_common.gd` and none is used twice. On paper, 76 walking targets were re-pathed from the outer gate; none got longer by more than 1 m.

**The three homeless people** use `E_ShedLow3x2_19` (Yukue), `E_LeanTo3x4_05` (Yomogi) and `E_ShedLow3x2_17` (Hineri). None of these is used above.

### What each home is built of
Kiran, 2027-01-02: *too much wood; the trade decides the walls.* **Built in the game** as wall materials on today's houses (`MATS` in `layout_common.gd`). Frames, doors and roofs stay timber and thatch. The sketches above are older and still show boards.

![The smith: stone](walls_smith.png)
![The stable: stone below, timber above](walls_stable.png)

| Walls | Homes | Why |
|---|---|---|
| **Fieldstone** | The smith (`E_HouseLong_04`, new: forge, anvil stone and bellows outside), the potter's workshop, the dues-keeper's counting shed | Fire, and things worth stealing |
| **Stone foot, boards above** | Stable, butcher, the gang | Hooves, blood and water below; timber above |
| **Stone foot, clay above** | Dues-keeper, dyer | Can pay for it; splashes |
| **Clay** | Cloth trader, storyteller, weaver's workshop | Dry and even inside |
| **Cobbles set in clay** | Bone reader, brewer, the half-fallen house | Cool, and free from the river |
| **Cobble foot, woven reed above** | Cattle keeper, guardian's mother (she weaves mats) | Made by hand from what grows here |
| **Woven reed** | Abstainer, the child's den, basket maker's workshop | The cheapest |
| **Boards** | Woodworker, porter (Nine Doors), houses on posts in the river | Their trade, or too heavy otherwise |

Ordinary neighbours get a mix in which the same wall rarely stands twice side by side. Only 22 of 201 buildings are boards alone. *Sources:* stacked stone is known from burial chambers and clay walls from 5th-century houses; **whole stone houses are our invention.**

## 3. The butcher: one animal, three doors

![Butcher, from the street](townspeople/home_butcher.png)
![Butcher, from the back lane](townspeople/home_butcher_back.png)

**The idea:** the animal comes in whole at the back, is divided in the butchery, and leaves as meat at the street stall. Walking round the house tells the whole trade.

**From 20 m:** a rack of five tall forked poles above the back slope, with split sides and hide strips on a crossbar. Behind it, the butchery's low bark roof with one raised smoke flap. At night an ember glow comes from the back, not from a window.

**The butchery**
- **Frame:** six posts with the bark on. Fully open to the passage; split boards at the back and north, smoke-black above the shoulder.
- **The block:** a slice of trunk 0.9 m across, worn into a saddle by three generations, under the smoke flap in the only shaft of light. Two small iron knives and a stone hammer. **No cleaver.**
- **Hanging beam:** two split boar sides and a deer haunch on **wooden toggles and rope**. We found no early iron meat hooks. The first toggle is always empty, with a pale official tie: the best cut has already gone inward.
- **Salt corner:** three waist-high jars with leaf lids. Salting before drying is [S].
- **Drying rack** over embers, in the open south-west corner. Smoking has no source, so call it drying.
- **Hide frame:** one deer hide laced in a square, leaning like a door. It glows when the fire is behind it.
- **Sorting shelf:** antler, hoof, shoulder blades, long bones, bristle, sinew. An 8th-century poem lists uses for a deer's flesh, hide, antler and hair [A: [*Man'yōshū* 16](https://ja.wikisource.org/wiki/万葉集/第十六巻)]. Blades go to Okibi, antler to the tools stall, bristle and sinew to Masame.
- **Floor:** raked sand, a plank gutter, a broom. No flies, no gore, no squalor.
- **Pig:** one dark, bristly pig in a hurdle pen at the south end, gone on some visits. Nothing is ever shown being killed. No ox stands here.

**The house:** leaf parcels hang at the door in graded sizes, and the smallest has nobody's knot on it: whoever asks gets it. Salted hands have bleached the back doorpost to chest height, with a lower patch for his sons. Nine bowls on a shelf and a bench facing the street, where he eats with whoever passes. Two rival charms, two half-finished benches: **he can't decide.**

**His trouble:** the gang's store is 0.3 m from his wall, and they made him share it. There is a new hole in his boards, covered by a mat from **their** side. The second toggle carries a dark cord: **the order takes the first cut, the gang the second.**

**After the midpoint:** block and toggles are bare. The hide frame has become a family's windbreak. One pot of bone broth, bowls of one size. The gang's mat is nailed shut **from his side.**

**In play:** the **passage beside** the butchery is the route; the building itself is closed at the back. It ends about 2.5 m from the cut-through crew. The hide hides her while she stands still, and the fire behind it throws her shadow. `E_LoftOpen_03` already hangs over the passage.
**Watch for:** the front wall can't move (the test measures the street at r 145, 147 and 151). Run the pocket test, because the firewood steps may have been a way out of one.

## 4. The stable: the animals have the better house

![Stable, from the yard](townspeople/home_stable.png)
![Stable, from behind](townspeople/home_stable_back.png)

**The idea:** new posts, fresh thatch and deep straw, beside a keeper's house with a patched roof.
**From 20 m:** one long, low, open roof with three heads over the rail, and a tall fodder rick.
- **Three pole stalls** with a sloping floor and a drain, chaff trough, water jar, hobbles, a manure heap behind a leafy fence, and a one-horse loading beam.
- **Each stall has a salt dish.** Large amounts of salt pottery at a 5th-century horse site are read as salt for the horses [A: [Osaka](https://www.pref.osaka.lg.jp/o180150/bunkazaihogo/maibun/23-1sitomiyaumadokou.html)]. This is what Yomogi's line is about.
- **Harness:** rope halters and wooden pack frames. One belled chest band hangs on a peg for when the order sends for it.
- **Her trouble:** her bed is against the stall wall, with a hole at pillow height so she can hear them breathe. Three worn halters hang by the door, one per horse that died.
- **The gang:** order property, so they won't touch a horse. They tax the **fodder**: the rick has a neat square bite out of it.
- **After:** two stalls are empty. Families sleep in the clean straw.
- **In play:** the yard is a **through-route** with cover, open to the ring street and to the west at r 133–138. Rails give crouching cover. Horses are tethered and never ridden.
- **Watch for:** the rick must not be climbable: the yard fence is 6 m away.
- **Evidence:** we found **no early stable building**, so this one is invented.

## 5. Cattle: one roof, two families

![Cattle house](townspeople/home_cattle.png)

**The idea:** left half grass wall and door, right half open byre, with the ox's head and his own window side by side.
**From 20 m:** a lopsided gable, closed and high on one side, open and low on the other, and a pair of horns against the light.
- Two oxen for hire by the day, one cord on the post for each customer. Pack saddles, nose ropes, a log sled, a scratching post rubbed to a waist. **No cart and no plough.**
- **His trouble:** one bowl, one stool, and a brush that is the best thing he owns.
- **The gang:** he pays, but hung their cord loop on the ox's rope instead of his bar. He is ashamed of it.
- **After:** one ox has been called back, and a family sleeps in its half.
- **In play:** this lane is the **free way round the tolls. No fenced pen:** it would close the lane. Both oxen stand inside or at a rail within 1.2 m of the wall, which leaves about 3.5 m.
- **Evidence:** an open-sided cattle building is attested in the 6th century (Kuroimine, above). Sharing one roof with the keeper is ours.

## 6. The other homes

### Tamoto: the house that pretends to be falling down
![Cloth trader](townspeople/home_cloth.png)
- **From 20 m:** three bare cloth poles leaning over the street. Another trader's would be full.
- **From 8 m:** a loom behind slats with half a bolt on it; her stall has a closed chest, folded hemp and a measuring cord nailed along the bed.
- **From 2 m:** the wall props carry no weight, and the wall behind the ragged mats is tight and sound. A strip of fine green lining is caught in the back door.
- **Gang:** loop on the bar, and she re-tied it herself because bad knots offend her.
- **After:** the props are gone and the house stands up straight.
- **Play:** the back door gives onto the lane; hanging cloth blocks sight. **Watch for:** keep the roofline: a loft, two stalls and two washing lines hang on it.

### Nawate: cords in the dark corner, baskets in the light
![Dues-keeper](townspeople/home_dues.png)
- **From 20 m:** the flat-topped pyramid roof, and one pole with a single basket hoisted on counting days.
- **From 8 m:** the counting shed: one measuring basket on a stone, a levelling stick, three sacks, a kneeling hollow worn in the floor.
- **From 2 m:** an ordinary stall basket stands beside it, and it is **smaller. The dues basket holds one tenth too much:** ten baskets make eleven, and the eleventh is the one a family had left. A second, tiny row of pegs sits at child height, where his daughters copy him in coloured string.
- **Gang:** no sign at all. He looks away.
- **After:** eleven empty nails, the basket split open, and a cord for his own house.
- **Play:** the shed is a dead end under a lit pole. **Watch for:** move nothing west, where the jump margin is 0.2 m.

### Masame: perfect work inside, rejects on his own roof
![Woodworker](townspeople/home_wood.png)
- **From 20 m:** timber ends sticking out of the store like bristles, and a row of carved water birds on the shed beam, one for each family moved out.
- **From 8 m:** seven finished hoes on eight pegs, logs sorted by thickness, a half-split trunk with wedges in it.
- **From 2 m:** his son's bad carvings on the best shelf. Waste is **chips, never curled shavings**; tools are adze and wedge, no plane.
- **Gang:** thick homemade bar: he refuses. They burnt a corner of the store, and the new boards still show. They buy his handles, so **he armed them**, and he knows.
- **After:** stakes instead of hoes. The birds are gone, one to each doorstep that wanted it.
- **Play:** the clear way up to the south roofs. **Watch for:** it is the only `house_mid_lean`, and the test needs one. Keep `Stack_4`.

### Machi: a bed made for someone who doesn't come
![Guardian's mother](townspeople/home_mother.png)
- **From 20 m:** finished mats standing on end like a row of tall, patient people.
- **From 8 m:** the waiting shelter: a low mat frame, stones on cords, soaked rushes, neighbours waiting for news.
- **From 2 m:** one step is swept, and one is left alone because his footprint is in the dried mud.
- **Gang:** thick bar, no loop. They watch the door for free, and she is furious.
- **After:** every mat is unrolled, with a Breach child asleep on each.
- **Play:** the hood is a duck-in, not a safe hide. **Watch for:** nothing solid over 1 m within a jump of the hood.

### Ninai: Nine Doors
![Porter](townspeople/home_porter.png)
- **The idea:** the walls are other people's doors. **One opens.**
- **From 20 m:** two loaded back-frames on the rack, taller than the eave. They look like people standing.
- **From 8 m:** rope coils by length, padded straps, loads labelled by knot.
- **From 2 m:** her own door is the plainest. One of the others carries a child's height marks: Komori's.
- **Gang:** empty brackets. She owes them, and wants the bars back. **She keeps the doors, they keep the bars.**
- **After:** twelve doors or more. The one that opens lets Breach families through.
- **Play:** the right door is a way through or a hide; the false ones are a trap in a chase. **Watch for:** the sleeping dog needs 1.3 m of bare wall.

### Komori: a heap of baskets, one with legs
![Child's den](townspeople/home_den.png)
- **From 20 m: nothing.** This is the one home that hides from the skyline rule. Her only sign is a piece of pot on a thread, turning at the upper window.
- **From 8 m:** too many baskets for one family.
- **From 2 m:** street finds sorted by colour, a nest of Ninai's old straps, a row of ten pebbles with one set apart.
- **Gang:** they don't know. Only Tsubute has noticed.
- **After:** the basket hangs on a nail, and the pebbles are in one row.
- **Play:** a small hide reached round Ninai's corner, with three holes to look out of. Never show her hurt or used as bait.

### Mukashi: a house that is mostly audience
![Storyteller](townspeople/home_story.png)
- **From 20 m:** a wide low roof propped up at the front like a raised eyelid, string figures and gourds along its lip.
- **From 8 m:** a raised plank seat with a zither, worn log benches facing it, forty objects on the back wall, one for each story.
- **From 2 m:** one peg is empty: the story he tells wrong. Ropes at hand height run from bed to seat to hearth, and a carved block lets Ninai load him. His movement is drawn as skill.
- **Gang:** loop on the bar. He is honestly grateful: when the order's men wanted his corner cleared, the gang stood in front of it. He makes them fetch water.
- **After:** the benches are beds.
- **Play:** guards pass 2.6 m away. Sitting among the listeners could hide her (new rule, later).

### Nagori: the worst hut on the cleanest ground
![Abstainer](townspeople/home_abstain.png)
- **From 20 m:** wild, sagging thatch and one thin pole with the count cord, one knot per day, far too long.
- **From 8 m:** a raked ring with one path of his own footprints. Food without meat stands exactly on its edge.
- **From 2 m:** a silent caged bird, and a comb and water jar placed where he can see them and not use them.
- **Gang:** nobody bars or robs the man who carries everyone's bad luck.
- **After:** the cage is open, and a child's footprints cross the ring.
- **Play:** crossing it leaves her footprints, and people look. **Watch for:** `E_RoofGap_03` rests on the roof.

### Okibi: a curtain of cracked bones
![Bone reader](townspeople/home_bones.png)
- **From 20 m:** a ragged white fringe under a soot-black gable.
- **From 8 m:** a small fire, clean shoulder blades, a sieve, two lidded pots.
- **From 2 m:** **the pale pot is turned to the wall.** That is the ash that works. Her husband's bow, unstrung; the old dog's bed, better than her own.
- **Gang:** loop on the bar, paid in ash, always a pinch short. Their bad bone hangs lowest.
- **After:** the pale pot is empty.
- **Play:** the curtain hides a crouched figure by the wall. **The riskiest plot of all:** 0.7 m from the fence by the shut shortcut. Same collision, nothing higher, nothing to climb.

### Somegi: every failed colour, and one gap
![Dyer](townspeople/home_dyer.png)
- **From 20 m:** long wet strips flying from two poles above the ridge, the only moving colour on the quiet lane.
- **From 8 m:** three vats (straw yellow, acorn brown, dark mud), a wringing post with a polished waist, a stained gutter.
- **From 2 m:** the failed strips are pinned up in order, with **one gap left bare**. A rice jar stands behind the house, fuller than it should be.
- **Gang:** loop on the bar. They covered her missed payment; next season she owes both.
- **After:** the vats are cold, and the gap is filled.
- **Play:** wet cloth is moving cover, and the drying room has two ways out. Keep indigo out, and any red above 3.3 m.

### Migiwa: two black birds over dark water
![Fisher](townspeople/home_fisher.png)
- **From 20 m:** the open wings, and a great scoop net on a bent pole.
- **From 8 m:** perch rail, split fish on racks, a net half mended, neck cords, a wooden bell.
- **From 2 m:** a rope at chest height along the whole water side, polished by fear. **She can't swim**, and the rope says so. The third perch is empty.
- **Gang:** thick bar: she refused, so they took the bird. It stands unhappily at their house.
- **After:** the third bird is back, and the rope has been carried across the river for children to hold.
- **Play:** river route. Keep the middle 3 m of the bed clear.

### Kamebe: jars that breathe · *cut first*
![Brewer](townspeople/home_brewer.png)
- **From 20 m:** a leaning stack of upside-down jars, and thatch bleached by steam.
- **From 8 m:** jars sunk along the wall foot, leaf lids lifting and settling, three log seats round an open one.
- **From 2 m:** one jar is dry and full of stones: his own, from his drinking days.
- **Gang:** loop on the bar; they drink on credit, and their marks cover a doorpost.
- **After:** dry jars, with children asleep in the big ones.
- **Play:** a place to overhear gossip.

### The House of Bars: the gang
![House of Bars](townspeople/home_gang.png)
See [GANG](GANG.md), section 4.

## 7. Telling them apart from 20 m

| Skyline | Home | Skyline | Home |
|---|---|---|---|
| Five forked poles, hanging sides | Butcher | Long wet strips flying | Dyer |
| Long low roof, three heads, rick | Stable | Open wings, bent net pole | Fisher |
| Lopsided gable, horns | Cattle | Leaning stack of jars | Brewer |
| Bare leaning poles | Cloth | White fringe, black gable | Bone reader |
| One hoisted basket | Dues-keeper | Wild thatch, knotted cord | Abstainer |
| Timber bristles, row of birds | Woodworker | Raised-eyelid roof | Storyteller |
| Tall standing mats | Mother | Two person-like loads | Porter |
| Nothing, on purpose | Child's den | Fence of upright bars | Gang |

![black](townspeople/homes_sil.png)
Black fill, same order.

**What the sketches say**
- **All sixteen rooflines differ** in the row.
- **Weakest from straight ahead: the storyteller** (a plain block until you see under the lid) and the **stable**, whose rick needs room around it or it disappears behind the two roofs.
- **Porter:** the two loads are what you recognise; the nine doors only show from close by. So the rack must stay on the street side.
- **Covered shells work** for the cloth trader, dyer, bone reader and gang. The woodworker's and mother's houses are ordinary houses with strong things on top, which is right for houses we keep.
- The sketches show the idea, not the exact plot: the butchery's passage is drawn 2 m wide, and roof heights are close to today's but not measured against them.

## 8. Building them, next round
**First, Kiran's permission for P to build these homes and animals, written into `CLAUDE.md` and `OWNERS.md`.** The present exceptions cover only the four small and three better-off houses. Humaira hasn't been asked.

1. **Fix the naming trap.** Names in `layout_common.gd` are places in a list, so removing one renames every later house and moves its household. Allow a fourth field that swaps the scene in place, and an empty `[]` placeholder for a removed piece. The layout loop and the `LOOKS` loop in the city test must both skip it. Delete that node's line in `homes.gd`, or `place_common.gd` stops.
2. **Build in this order:** butcher, stable, porter with the den, cattle, gang house; then fisher, widow, dyer, storyteller; then cloth trader, dues-keeper, woodworker, mother, abstainer; brewer last.
3. **After each:** layout, rebake, ground, rebake, replant, both city tests. Run the pocket test at the butcher, stable, cattle and gang house.
4. **Measure speed** after the butcher and after the stable. About 3.3 ms per frame is left for people, animals and guardians together.

**Test numbers that will change:** small houses 40 → 38, stacks 20 → 16, built-out pieces 22 → 21. The better-off houses stay at 7, and `dog_*` nodes at exactly two.

**Cut first, in this order:** brewer; the dyer's drying room and the woodworker's store model; the live pig; the third horse and the second ox; the storyteller's new roof.
**Never cut:** the butchery, one horse, one ox, the nine doors, the signs on the door bars.

**Not measured:** camera, jumps, roof poles, the real frame rate, and whether the tested roof and river routes still pass.
