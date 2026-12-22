# Common ring: three better-off houses

Status: **built and placed, 2026-12-22.** All three are finished game models with collision, and seven copies stand in the Common ring.
For Kiran and Humaira to react to. Scope: the "middle class" of the Common ring, which is still the poorest ring inside the walls ([CITY.md](../../CITY.md)).

![Today's small house, then the dues-keeper's, the woodworker's and the guardian's family's](common_buildings/house_mid/side_by_side.jpg)
*Left to right: today's small house, dues-keeper, woodworker, guardian's family.*

**Walk round them:** open `scenes/levels/sandbox/MidHouses.tscn` and press **F6**.

## Decisions for Kiran
1. ~~May P model these three?~~ **Yes** (Kiran, 2026-12-22): in `source_art/env/city_house_mid/**` and `assets/env/city_house_mid/**`, these three only. Humaira hasn't been asked.
2. ~~Seven copies replacing seven small houses?~~ **Placed** after Kiran's go-ahead to place the houses (2026-12-22). The better-off homes are now about one in six.
3. **Clay walls stay out.** Nango, near Nara, had thick clay-walled houses for its middle layer. Clay walls are the more plainly Korean form, and smooth clay is on the small house's "never" list. (So is a porch: the hood and the open corner are deliberate exceptions for better-off homes.) The national research institute says post-built homes were also seen as an immigrants' way of living, and we already use those. Nango has a middle-sized post-built house too, so we lose nothing. **(recommended: leave out)**
4. **Both of you: two places are lower than 2.4 m.** `ART_SPEC.md` locks that passage height. The woodworker's shed is about 2.2 m inside and 1.92 m under its low outer beam, because it has to fit under the eave. The dues-keeper's corner is 2.55 m, but 2.30–2.35 m on its raised log floor and 2.39 m under the side beam. The hood is 2.41 m. She is 1.7 m and walks through all of them. **(recommended: allow it for these two)**

## The idea
**A poor house has a door. A better-off house also has a roofed shadow you can stand in.** Only a family with something to spare can roof a space nobody sleeps in. That is our rule for the game, not a finding. For the player it means one thing at a glance: a bigger roof means cover here.

They are the small house's family, not a new style. Same boards, thatch, rope and doors. What changes is the same on all three:

| | Small house | Better-off house |
|---|---|---|
| Walls | 6 × 5 m, 30 m² | up to 7 × 6 m, 38–42 m² under the main roof |
| Eave / ridge | 2.60 / 4.80 m | 2.85 / 5.45 m (storehouse 6.2 m) |
| Thatch at the eave | 0.30 m | 0.42 m |
| Window | one, 0.50 m | a 0.90 m slatted one at the front, plus a small one at the side and one at the back |
| Floor | earth | part log floor: cut log ends show at the foot of one wall |
| Outside the walls | nothing | one open, roofed place |

Told apart at 30 m from the street, without colour: a flat-topped pyramid; a gable with a low shed on one side; a long roof along the street with a small gable breaking its eave. From behind they look like bigger small houses.
Kept below the Officials: earth floors, no legs, no closed fence, no gate, no porch on more than one side.

## 1. The dues-keeper's house · `house_mid_corner` · 3 copies
![The dues-keeper's house](common_buildings/house_mid/corner.jpg)
Hipped roof, 7.0 × 5.5 m, with one front corner cut away under the thatch and a single post holding it up.

- **Who:** the family that gathers the dues for about twelve homes. They aren't officials. They answer to them.
- **Why better off:** a home owes 10 baskets a year ([economy plan, section 2](DISTRICTS_ECONOMY_PLAN.md)), so twelve homes make 120. The keeper may keep 1 in 20, which is 6. An ordinary home has 1 to spare in a normal year. They have 7.
- **What it tells you:** neighbours who want their own rice walk through or right past this corner. Twelve knotted cords hang there on smoke-black planks, one for each home, and two are far longer than the rest. Everyone in the lane can see whose. The seat of split logs is where people wait. Few are asked in.
- **In play:** a dark corner with two ways out. Guards can't path through it, so they must go round. Only spot 1 has a patrol walking close by. At spot 2 the nearest guard with a view is 17 m off, right beside the existing hiding place at the shrine stores, and none passes spot 6. Those two are story corners until a patrol is routed past them.
- **Grounded in:** taxes, granaries and markets watched by officials (Wei chronicle, 3rd century); knotted cords instead of writing (Book of Sui, 7th century); hipped roofs on ordinary ground-level houses (Nakasuji, rebuilt). **Ours:** the open corner, the office and its share, the cords on a wall, the outdoor seat.

## 2. The woodworker's house · `house_mid_lean` · 1 copy
![The woodworker's house](common_buildings/house_mid/lean.jpg)
Gable to the street, 6.5 × 6.0 m, with a 2.7 × 4.4 m work shed leaning on one side under a roof of bark, held down with his own split boards.

- **Who:** a master woodworker, his wife, a son, and two hired hands who use the second door.
- **Why better off:** when a family can't pay its rent, the iron hoe goes back to the Forge Row and they farm with wood the next year. He carves the wooden ones. He does well when his neighbours do badly. The woodworker's workshop by the river (`Roof_C`) is his too: rough blanks are cut there and finished here.
- **What it tells you:** seven finished hoe blades on eight pegs. A log half split, wedges still in it. A board with three hoes cut in a row and not yet parted, as in the Yayoi finds. The shed is roofed in bark like a poor man's, held down with boards he couldn't sell: perfect work inside, seconds on his own roof.
- **In play:** the clear way up to the south roofs. From the firewood stack to the shed roof, to the thatch, to the next house. The pale boards across the bark already mean "you can stand here". Under the shed: a dark walk-in bay with a screen at the back.
- **Grounded in:** wooden hoes, and boards split with wedges because there were no saws yet (Yayoi finds, Okayama paper); a cattle shed with a roof and no walls (Kuroimine); a middle layer thought to have managed craft workers (Nango). **Ours:** a shed leaning on a home, hired hands, his trade in lost hoes. An all-board roof was dropped: boards on a roof were a mark of high rank.

## 3. The guardian's family · `house_mid_hood` · 3 copies
![The guardian's family's house](common_buildings/house_mid/hood.jpg)
Long roof along the street, 7.0 × 6.0 m, with a small grass-walled entrance hood that pushes up through the eave over the door.

- **Who:** an old mother, a wife and small children. One child of this house was given to the guardian order.
- **Why better off:** the child's share of the ration rice comes home, though the order's own store is running low and the basket gets lighter. The plan already says a child in the order is one of two ways to move inward. Its Guardian Families' Row is the next section round (90–150°), so these three are the families that didn't fit there. If the child dies, the house goes.
- **What it tells you:** a sleeping mat is rolled and hung up dry under the eave. Nobody uses it. In the hood stands one measured basket, the only one on any of the three with a tie round it: the child's ration, sent by the order, delivered and not yet taken in.
- **In play:** a doorway to duck into between patrols. One way in, and no way up. It isn't a safe hide: at spots 3 and 7 the ring-street patrol passes about 5 m away and can see in. Spot 5 is the quiet one.
- **Grounded in:** small gabled, grass-walled entrance hoods (Nakasuji, rebuilt, on pit houses, with the door in the outer face). **Ours:** a hood on a plank house, its open front, the ration share, the mat, losing the house. **Risk:** a gabled porch over the door can remind people who know Japanese houses of an Edo-period headman's entrance. Grass walls, rough posts and no step keep it humble; ask someone who knows before it is final.

## In the street
![In the game's own light, in a test copy of the Common ring](common_buildings/house_mid/street.jpg)
*The finished models in a test copy of the ring. Buildings in flat colour are still grey stand-ins.*

| Spot | Replaces | House | Place (wedge x, z) and turn |
|---|---|---|---|
| 1 | `E_Inner_05` | dues-keeper | east (14.8, 111), 0°. Storehouse `E_Inner_02` moves to (23.9, 111) |
| 2 | `E_Plaza_01` | dues-keeper | east (−11, 95.75), 0° |
| 3 | `E_South_00` | guardian's family | east (−6, 128.5), 180° |
| 4 | `E_South_08` and its millet plot | woodworker | east (−24, 128.5), 180°. Firewood stack at (−30.55, 129.5) |
| 5 | `E_South_16` | guardian's family | east (26.9, 128.5), 180° |
| 6 | `E_South_17` and its plot | dues-keeper | east (26.5, 136.75), 0°, facing storehouse `E_South_18` |
| 7 | `W_SouthMid_04` | guardian's family | west (19.5, 129.5), 180°. A metre further back than first planned: at 128.5 a katana jump from the hood cleared the yard fence |

**Rules for placing them**
- Never put two of the 7 m houses side by side.
- Spot 1: keep it at x 14.8 or further east. At 14.4 a sprinting katana jump reaches the officials' stores and gets round the shortcut gate. The margin is only about 0.2 m.
- **The shut shortcut is now safe from above.** Invisible walls stand on top of the two fences round the workshop yard, 11 m high (`Boundary_Invisible/ShortcutFence` and `Boundary_Invisible/West/YardFenceShape`), and the city test checks them. Spots 1 and 2 can still be used to reach roofs, so ask yourself what a new shed or stack beside them opens up.
- No fence near a dues-keeper's house, on any side: from a 1.5 m fence she reaches the eave. At the open corner the log floor is step enough to reach the fence.
- No crate or fence taller than 1 m within a jump of a hood.

## Tested
- **In the level:** the city test passes with all seven in place: number and models, both navmeshes, closed edges, patrol loops, the shortcut, and her street, roof and river routes.
- **Two ways round the shut shortcut were found and closed.** From the shrine's altar onto the hackberry's trunk and over the gate (9 seconds; the trunk is now too tall to stand on). Over the roofs to the hood at spot 7 and over the yard fence (31 seconds; the house moved back and the fence got its invisible wall). Both runs were repeated in the level afterwards and fail.
- **Hood:** 176 jumps from the ground and from the street crate at spot 3, in both forms, none reached it (measured in a copy, before the ground was shaped).
- Stack → shed roof → main roof → next house works. From the ground, the stack is the only way up. The fallen fences of the plots in the back row also lead onto these roofs.
- She walks into and out of the open corner, the shed and the hood without catching, and guards can't path into any of them.

## Cost
13,618, 14,510 and 13,514 triangles. **That is over `ART_SPEC.md`'s 1–10k for an environment piece**; it is a starting value, so it is a question for Humaira, not a blocker. With their detail levels the far copies draw far fewer. Seven copies are about 96,000, some 29,000 more than the small houses they replace. They use the small house's textures. Two new material files (`MAT_city_mid_thatch`, `MAT_city_mid_timber`) hold their own wall size, eave height and wear: they come out much less grey and mossy than a small house can.

## How they are built
`source_art/env/city_house_mid/scripts/build_house_mid.py` runs the finished small house's own part functions with new measurements. Give it `corner`, `lean` or `hood`:

```powershell
python -I source_art/characters/guardian/scripts/blender_run.py source_art/env/city_house_mid/scripts/build_house_mid.py corner
```

It writes the model only if every check passes: triangles, closed parts, nothing floating, walls and roof on the collision, headroom, texture bands. Then run `godot --headless --path . --import`. The files are lockable: lock them first if they are read-only.

## Not checked
- **The camera under these roofs still needs an answer.** It normally sits 4 m behind her. When she stands in cover and looks out it is pushed in to 1.3 m in the middle of the open corner, 1.9 m in the shed, and 0.2–0.3 m at the back of all three, which is inside her head. Either fade her body up close or let the camera ignore these small roofs. Try it by hand in the test scene.
- Guards noticing her in the shadows: that system doesn't exist yet. Only clear lines of sight were counted.
- Frame rate with the new houses, and anything with crowds.

## Main sources
Most of the evidence is 5th–6th century. No middle-rank home from our own period (3rd–4th century) was found.
- A middle layer in medium-sized houses, thought to have managed craft workers: [Nango, Nara Basin](http://www.kashikoken.jp/museum/yamatonoiseki/kofun/2019.21.nango.html). The museum links the site's crafts and its later middle layer to immigrants from the Korean peninsula. We take only the social layer.
- Size: [post building, Mamashita](https://naganomaibun.or.jp/uploads/R8mamasita_gensetu.pdf), 7.5 × 6 m worked out from its 5 × 4 bays. It may have had a special use, so it isn't a proven home.
- Part log floor on rice husk: [Nishinumata survey](https://sitereports.nabunken.go.jp/files/attach/7/7859/5802_1_%E5%8F%A4%E5%A2%B3%E6%99%82%E4%BB%A3%E3%81%AE%E3%83%A0%E3%83%A9%E3%81%A8%E7%94%9F%E6%B4%BB.pdf). Reading it as a sign of wealth, and its ends showing outside, are ours. The survey puts posts at 1.8–2.4 m above ground; ours are taller for play.
- Farm units with several kinds of building, partial fences: [Kuroimine](https://www.city.shibukawa.lg.jp/kankou/000373/000375/p000291.html) and [the excavator's handout](https://gunmaibun.org/assets/img/kanaiura/pdf/iseki/iseki002.pdf). Reading more kinds as more wealth is ours. The cattle shed: [national heritage page](https://online.bunka.go.jp/heritages/detail/216059).
- Entrance hood, hipped ground-level house: [Nakasuji panels](https://www.ohoka-inst.com/nakasuji_iseki222.pdf)
- Wooden hoes, splitting with wedges: [Yayoi woodworking, Okayama](https://www.city.okayama.jp/kurashi/cmsfiles/contents/0000005/5385/000300440.pdf)
- Taxes, markets, knotted cords: [Wei and Sui chronicles in English](https://sites.pitt.edu/~annj/courses/notes/source_of_jphist.html)
- Boards on a roof as a mark of rank: [JAANUS, itabuki](https://projects.mcah.columbia.edu/jaanus/record/itabuki) · the Edo entrance: [JAANUS, genkan](https://projects.mcah.columbia.edu/jaanus/node/4437)
- Clay walls and post-built homes as immigrant ways: [national research institute](https://www.nabunken.go.jp/nabunkenblog/2019/08/20190801.html)
