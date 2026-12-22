# Common ring: designs for the remaining buildings

Status: **design only, 2026-12-22. Nothing here is modelled.** For Kiran and Humaira to react to.
Scope: the poor district by the middle gate ([CITY.md](../../CITY.md), "First district"), not the Outer ring. The small house and its three variations are already finished. The three better-off houses have their own page: [HOUSE_MID_DESIGN](HOUSE_MID_DESIGN.md).
Exact part measurements are in [COMMON_BUILDINGS_PARTS](COMMON_BUILDINGS_PARTS.md).

## Decisions for Kiran
Anything marked **(recommended)** is what the designs below assume.

1. **May P model these by Blender script?** Today's exceptions cover only the guardian, the four small houses and the three better-off houses, so nothing here can be built in `source_art/` or `assets/` yet. One exception that names all of these pieces would do. Humaira hasn't been asked.
2. **Butcher:** a stall with hanging meat **(recommended)**, not a shed. The Killing Ground keeps the sheds, smoke and hides. This changes the plan's sections 3 and 5.4.
3. **The save shrine:** its red gate is a later shape than our period. It is also used in Zone 01, so it needs its own decision. Left alone here.

## The rules that hold it together
- **On legs means goods, on the ground means people.** This is already true of every house in the ring.
- **Pale planks mean "you can stand here":** decks, bridges, ramps, stack lids. Gates that never open use the darker boards.
- **Red means cloth being made or sold.** It also leads the eye: from the gate to the market, and up to the first roof.
- **Officials use undyed rope and undyed cloth**, as in the Stronghold.
- **No collision changes** to the pieces already placed. Only the new tower and the potter's mound need a rebake.
- **Never:** crossed roof ends, ridge logs, a bar across two posts against the sky, tiles, plaster, paper lanterns, stone bases. They read as shrine, high rank, or the wrong period.

## The buildings

### Storehouse · `storehouse` · 16 copies
![Storehouse beside the finished small house](common_buildings/storehouse.jpg)
A plank box on ten posts under the thickest roof in the lane. The boards run sideways and lock at the corners, where the small houses' boards stand upright. Flat boards on the posts keep rats out.
- **Story:** the hatch is barred, the ladder is tied up in public, and knotted cords on the bar record who owes what. Two of the 16 stand open and empty.
- **Whose:** the three in a row by the tower belong to the officials: straight row, one undyed tie, no cords. The other 13 are each shared by three or four homes.
- **Play:** reed screens between the legs show why she can't crawl under. The tallest roof in the lanes, so a good lookout.
- **Grounded in:** a village store with a 1.2 m floor and ten posts (Nishinumata, 5th–7th century), and rat boards of 60 cm. **Ours:** plank walls on a Kofun store (theirs was probably grass), the cords on the door, the reed screens.

### Long house · `house_long` · 6 copies
![Long house with two stalls](common_buildings/long_house_and_stalls.jpg)
One big household under 11 m of roof: grass walls above a knee-high plank skirt, a pale straw ridge instead of dark bark, a door in the gap between the stalls.
- **Story:** one end works, the other sleeps. The long slatted window opens behind the family's own stall.
- **Changes from the greybox:** both doors move to z −0.5. Today's door is hidden behind a stall on four of the six. Turn only `E_MarketHouse_W0`, so the row isn't mirrored.
- **Grounded in:** grass walls on tied poles, plank door, small slatted window (Nakasuji, Nishinumata). **Ours:** the size, the gable roof, two facing doors, homes lining a market street.

### Market stall · `market_stall` · 9 copies, 7 kinds
![Market street](common_buildings/market_street.jpg)
A crooked pole booth tied under the long house's eave, with a low plank bed and a sagging reed awning. The frame never changes; the goods say what it sells. A standard basket stands on every one, so the player learns the measure before finding the two that don't match.

| Spot | West side | East side |
|---|---|---|
| 0, by the tower | Salt | Cloth |
| 1 | Cloth: **the trader** (closed chest, mat half drawn) | Pots |
| 2 | Pots | (no stall) |
| 3 | Butcher | Food |
| 4, by the gate | Mended tools | Baskets and mats |

- Turn the four east stalls to face the street.
- **After the story's midpoint:** goods gone, upturned baskets on the bed, families sleeping underneath.
- **Grounded in:** cloth about 30 cm wide, thin salt cups about 10 cm high, basket finds. Markets are mentioned in the 3rd century. **Ours:** the stall itself. None has been excavated.

### Workshop · `workshop_flat_roof` · 4 copies
![Weaver's workshop with the roof ramp](common_buildings/workshop.jpg)
Not a flat roof but a drying deck: a heavy plank floor on posts with a low workshop walled in underneath. One shared building, four sets of props.

| Copy | Trade | What shows |
|---|---|---|
| Roof_A, top of the ramp | Weaver | Red cloth on the rail: the start of the rooftop route |
| Roof_B | Basket and mat maker | Mats, split cane |
| Roof_C, by the river planks | Woodworker | Tool blanks, chopping block. His home is one of the [better-off houses](HOUSE_MID_DESIGN.md) |
| Roof_Yard | Potter | Rows of pots, clay heap; door turned to the yard |

- **Play:** goods stay on the back edge, so a 2.4 m path is clear both ways. The gap in the drying rail is her way down to the back alley.
- **The Outer ring uses this building too**, so the rail and props go in the four trade scenes, not in the shared one.
- **Ours:** the whole idea of a deck on a craft shed. It is plausible, but nobody has found one. The crafts themselves are attested.

### Market tower · new · 1 copy
![Market tower beside a storehouse](common_buildings/market_tower.jpg)
A post watchtower with a boarded booth at its foot, where officials weigh and measure and take their share. Bare braced posts, a railed gallery with a drum, one steep thatched roof with a curl at each end.
- **Place:** east wedge (2.5, 116), between the officials' stores and the market. It leaves the middle of the stronghold in view from the gate.
- **Story:** two baskets in the window that should hold the same and don't.
- **Collision:** a box 3.0 × 5.9 × 3.0 m plus the roof shape. She can't climb it.
- **Grounded in:** rebuilt Yayoi watchtowers and a tower drawn on Karako-Kagi pottery. **Ours:** a tower for checking measures. The first version had closed walls below, but that form comes from Chinese pictures, so it was changed.

### Palisade, corner and closed gates
![Palisade and gate](common_buildings/palisade_and_gate.jpg)
Thick split boards gripped between lashed poles, with an uneven toothed top. The gate is the same fence grown tall, with a boarded top so it can't look like a shrine gate. It is barred on the uphill side only.
- **Wealth by placement:** no mended lengths on the officials' bank, about 1 in 6 in the Common ring, about 1 in 3 at the Breach.
- The two water gates and the river fence can be built from the same parts. They have no design yet.
- **Grounded in:** a board fence gripped by posts and poles (Akitsu, 4th century), post spacing at Makimuku, a 4th-century pivot door. **Ours:** the 3 m height (the only estimate is 2 m) and everything about the gate's size.

### Bridge, roof planks and ramps
![Bridge, rooftop planks and ramp](common_buildings/bridge_planks_ramp.jpg)
Log bridge with a crooked pole rail, tied plank walkways, and board ramps with cross-sticks for grip.
- Two trestles at the river's edge carry the 14 m rooftop crossing, which floats today.
- Turn planks A–B and B–C by 90°, or they rest on nothing.
- **Optional:** the bridge rails have no collision, so she walks through them. Fixing it means rebaking both districts.
- **Ours:** the deck, the rails and the rooftop planks. Only a bridge post has been found.

### Lamp post and firewood stack
![Lamp post and firewood stacks](common_buildings/lamp_and_firewood.jpg)
- **Lamp** (`lantern_post`): a hooded clay fire pot that throws its light one way. Its dark side becomes a real hiding place. The Outer ring needs a version turned round. *Grounded in:* small hooded fire pots of about AD 200–300. *Ours:* putting one on a post, 2.5 times bigger.
- **Firewood stack** (`crate_1m`): same 1 m cube, same height, with a pale lid that says "stand here". *Ours* entirely.

### The four trades
No new buildings. The **weaver** and **potter** work in workshops and sell at stalls. The **butcher** and **salt seller** only have stalls, because meat comes from the Killing Ground and salt from the coast. The potter also gets a low firing mound in the yard at west wedge (7.5, 104.5), cold or barely smoking, with a collision box of 1.6 × 0.5 × 1.6 m.

## What the review changed
Two separate checks ran: one against the real level, one against the sources (48 of 63 claims supported, 12 partly, 1 wrong and replaced, 2 pages that wouldn't open).
- Tower body: from a closed Chinese form to a braced post tower, and moved 1 m left.
- Storehouse: crossed sticks on the ridge removed. They mark a shrine.
- Workshop: the drying rail had two bars between posts, like a shrine gate. Now one bar in forked posts.
- Stall and long house: they assumed different doors. The long house's won.
- Red: it had six meanings. Now it has one.
- Ramps: short boards across poles, because no source shows such long planks being split.

## Cost
About 361,000 triangles more in this district, against about 380,000 for the 40 small houses and 1.4 million for the new plants. The planted district now takes 3.8–4.7 ms of GPU time per frame at 1080p, of 16.7 ms available, so there is room. It hasn't been measured with crowds. If something must shrink, thin the plants first, then the palisade.
Textures: the finished house's two sheets, one new small sheet for goods, and a few extra material files. One shared shader setting must be added; compare a small house before and after.

## Build order
1. The exception (decision 1).
2. One greybox pass with one rebake: tower box, potter's mound, turned stalls, planks and Roof_Yard. Run both city tests.
3. **Storehouse:** 16 copies, no new texture. The most visible gain for the least risk.
4. **Long house**, then **stalls**: the arrival street is then finished. Stop and look.
5. Palisade, corner and gates.
6. Workshops, planks, ramps and bridge together, because their decks touch.
7. Tower, then the lamp, firewood stacks and mound.

## Not checked
- How any of this looks through the painterly filter. The pictures are plain Blender sketches, not models.
- The tower's sight lines were tested in the running level with a stand-in box, but nobody has looked at it from the gate.
- Triangle counts are estimates.

## Main sources
- Store, houses and lashings: [Nishinumata survey](https://sitereports.nabunken.go.jp/files/attach/7/7859/5802_1_%E5%8F%A4%E5%A2%B3%E6%99%82%E4%BB%A3%E3%81%AE%E3%83%A0%E3%83%A9%E3%81%A8%E7%94%9F%E6%B4%BB.pdf) · board-walled store: [Toro reconstruction photo](https://commons.wikimedia.org/wiki/File:Takayuka.JPG) · [rat boards](https://www.jstage.jst.go.jp/article/mammalianscience/66/2/66_275/_pdf)
- Knotted cords instead of writing: [Book of Sui](https://www.ne.jp/asahi/ts/hp/file7/file703_wajin_den.html)
- Door, window, grass wall: [Nakasuji](https://www.ohoka-inst.com/nakasuji_iseki222.pdf) · house models: [Tsukuriyama No. 4](https://www.city.okayama.jp/kurashi/0000005064.html)
- Markets: [Wei chronicle, English](https://sites.pitt.edu/~annj/courses/notes/source_of_jphist.html) · [cloth width](https://www.pref.tottori.lg.jp/secure/1270101/CW3_TZ135D10.pdf) · [salt cups](https://www.pref.osaka.lg.jp/o180150/bunkazaihogo/maibun/kojima25-1.html) · [baskets](https://www.pref.tottori.lg.jp/secure/82344/kago93-158.pdf)
- Weavers and looms: [Kabutozuka figures](https://www.city.shimotsuke.lg.jp/manage/contents/upload/5821824673c0f.pdf)
- Watchtowers and the pointed fence: [Yoshinogari guidebook](https://www.yoshinogari.jp/.assets/Yoshinogari-ruins_guidebook.pdf) · the Chinese model we avoided: [its market tower](https://www.yoshinogari.jp/introduction/restore/kuratoichi/) · drawn towers and curls: [report 7966](https://sitereports.nabunken.go.jp/ja/article/7966)
- Fence: [Akitsu](http://www.shikoku-np.co.jp/national/culture_entertainment/20100120000256), [Makimuku](https://www.city.sakurai.lg.jp/material/files/group/54/tushin-1.pdf) · [pivot door](https://www.tokyo-np.co.jp/article/535420) · [shrine gate definition](https://projects.mcah.columbia.edu/jaanus/record/torii)
- Hooded fire pot: [Kyoto National Museum](https://knmdb.kyohaku.go.jp/eng/6656.html)
