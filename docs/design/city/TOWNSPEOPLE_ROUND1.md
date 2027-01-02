# The people of the Common ring: design round 1

Owner: P (Kiran) · Date: 2027-01-02 · Status: exploration, waiting for Kiran's look. Humaira hasn't been asked yet.

**What this is:** who lives in the Common ring, what they wear, own, want and do, with a rough 3D line-up to test that they can be told apart. It is a readability test, **not the art**, and nothing in the game has changed. Their houses are in [SPECIAL_HOMES](SPECIAL_HOMES.md), the gang in [GANG](GANG.md), and the rice economy behind it all in [DISTRICTS_ECONOMY_PLAN](DISTRICTS_ECONOMY_PLAN.md).

Redraw the pictures from the repo root with `/d/Blender/blender.exe -b --factory-startup --python-exit-code 1 --python docs/design/heroine/kit/render_town.py` (raw output goes to the ignored `docs/design/heroine/kit/out_town/`).

**Marks:** **[A]** attested, the page was opened. **[S]** seen only in a search summary, so unproven. **[R]** already in the repo. **Everything without a mark is invented by us**: every person, name, line, custom and use. Names are working names and need a native check.

![The fifteen residents](townspeople/people_front.png)
Left to right, and the same in every residents' picture: Tamoto, Nawate, Masame, Machi, Wakachi, Ninai, Komori, Mukashi, Nagori, Okibi, Somegi, Migiwa, Kamebe, Hazuna, Hanagi.

## 1. Four rules
1. **The time is a blend, and we say so.** Clothes, houses and animals are 5th–6th century. Customs come from a 3rd-century account. Law and poetry come from the 7th–8th centuries. No single century looked like this.
2. **Japanese sources only.**
3. **Recognise people by load and outline, not by face.** At 20 m one pixel is about 2.6 cm and the paint filter swallows anything under about 20 cm. So each named person has one **key shape** of 30 cm or more. Beads, paint and tattoos are rewards for coming close.
4. **Each person holds one contradiction,** and one odd detail at most.

## 2. Clothes

**The ordinary garment** is two widths of cloth joined down the middle, a gap left for the head, belted with cord, over bare legs and bare feet.
- Encyclopedia entries judge from clay farmer figures that ordinary people wore the head-through garment until about the 8th century, and that jacket with trousers or skirt belonged to the chiefs [A: [kotobank 服装](https://kotobank.jp/word/%E6%9C%8D%E8%A3%85)]. Say "probably": the evidence is a few tomb figures.
- Everyone barefoot, men's hair in a knot with cloth round the head, women's hair loose or bent back, men tattooed on face and body [A: [Wei Zhi, scroll 30](https://zh.wikisource.org/wiki/三國志/卷30), 3rd century].
- **The gain for us:** the heroine is the one in a belted tunic with tied trousers. Among bare-legged neighbours she stands out.

### Five steps of wealth

| Step | Who | Outline at 20 m | Hem | Cloth |
|---|---|---|---|---|
| **1 Falling** | Homeless, families about to be moved out | Narrow, ragged, mat on the shoulders | Uneven, mid-thigh to knee | Coarse bast, mud-dark lower third |
| **2 Scraping by** | Porters, field hands, most of the gang | Short square garment, or one bare shoulder; always a load | Above the knee | Acorn brown, two or three big patches |
| **3 Getting by** | Most homes and stalls | Full garment, clear waist | Just below the knee | Whole cloth, one colour |
| **4 Comfortable** | Woodworker, secretly the cloth trader | Two layers, two colours | Mid-calf | Finer, with a broad hem band |
| **5 Best in the ring** | Dues-keeper, guardian's family | The only two-piece: jacket, loose trousers or pleated skirt | Ankle, never the ground | Strong even colour |

Hem length, patching and layers as signs of rank are ours. In a street of 25 people, aim for about 3 / 9 / 8 / 3 / 2 from step 1 to step 5.

**Falling a step** looks like the same garment cut shorter, or a pale strip where the hem band was sold.

### Colours
Chosen so people read well; not measured from finds.

| Name | Hex | Steps | Name | Hex | Steps |
|---|---|---|---|---|---|
| Raw bast | `#8C7753` | 1–2 | Straw yellow | `#BFA04A` | 3–4 |
| Worn hemp | `#A08A63` | 1–3 | Gardenia | `#D09A35` | 4–5, accent |
| Acorn tan | `#9A7448` | 2–4 | Leaf green | `#76804A` | 3–5 |
| Acorn dark | `#4E3D30` | 2–5 | Rubbed blue-green | `#5E7F70` | 5 only |
| Walnut | `#6B4C34` | 2–4 | Dusk purple | `#6A4B5E` | 5, bands only |
| River mud | `#5F5A48` | 1–2 | Ash | `#B9B0A0` | small marks |

- **No red on people:** it is the heroine's. Dyed red cloth may hang above 3.3 m.
- **No blue-grey:** it belongs to the guardians.
- **No hem on the ground:** that is the mirror-priest's outline.
- **Nothing slanting across a back,** no high flat topknot and no comma beads. Those are the heroine's.
- **Officials wear pale, flat, unbroken cloth** (`#D9D5C8`). Poor people wear brown in at least two tones. Nobody else wears an unbroken pale garment. Nawate's one pale sash is the exception.
- Red body paint is attested, but we use ash or dull ochre `#8A6234` instead.
- Tattoos mainly on men, never only on the poor, never round a woman's mouth. Draw our own marks.

### Weather
- **Rain:** straw capes and plain shallow cone hats. Stall keepers pull the mat down; porters keep walking.
- **Night:** most people are indoors. Outside are one watcher, a few late drinkers, the gang's loop and the homeless.
- There are no daily timetables [R], only looks tied to the light.

## 3. The fifteen residents
Ages and families are first guesses. "Runs / swings" is what they do if she runs past, or swings the sword near them. "After" means after the midpoint.

### Tamoto 袂, "sleeve": cloth trader
- **Who:** woman, 44, step 4 pretending to be step 2. Her sister sells the salt next door; five shared children. Home: `E_HouseLong_00`.
- **Contradiction:** lies to officials all day and has never given a customer short measure.
- **Wants / fears:** one sale a day that nobody counts / her sister learning what the chest holds.
- **Look:** short and round, heavy eyelids, half a smile. Acorn dark, with a gardenia cloth roll. **Key shape:** a thick roll of stock cloth round her neck, so her head sits in a nest.
- **Habit:** folds, unfolds and refolds the same cloth, fastest when an official is near.
- **Ties:** buys essence off the record and passes it to Okibi. Owes Somegi one bolt (4 baskets). Nawate knows her dues are wrong.
- **Runs / swings:** keeps folding / drops the stall mat, and is open again a minute later.
- **Line:** "I never saw you. That's two baskets extra."
- **Rain and night:** takes the cloth in before the children / counts by touch in the dark.
- **After:** empty bed on the stall, and no neck roll. She cut it into blankets.

### Nawate 縄手, "path between paddies"; the first part is also "rope": dues-keeper
- **Who:** man, 51, step 5. Wife, two daughters. Home: `E_HouseMidCorner_00`.
- **Contradiction:** remembers every debt and every child's birth night, and recites both in the same flat voice. He harms people by counting, not by cruelty.
- **Wants / fears:** for the cords to come out even, just once / being the one who chooses who goes.
- **Look:** tall, narrow, tidy beard. Walnut jacket, loose dark trousers, one pale sash `#D9D5C8`. **Key shape:** a shoulder pole with a fringe of knotted cords at both ends. He looks like a walking curtain.
- **Habit:** runs a cord through his fingers at each door, sighs, walks on.
- **Ties:** knows which doors the Eaves cover and writes nothing down. Shares hot water and gossip with Machi.
- **Runs / swings:** calls a guardian, by the rules / calls, but pushes the nearest child indoors first.
- **Line:** "You owe three. Your girl was born in the rain. Three."
- **Rain and night:** the cords go under his jacket, next to the skin / one lamp, one cord, until late.
- **After:** the pole is bare. He has added a cord for his own house.

### Masame 柾目, "straight grain": woodworker
- **Who:** man, 47, step 4. Wife, son, two hired hands. Home: `E_HouseMidLean_00`.
- **Contradiction:** gives toys away, and can't look at a neighbour who rents a hoe. His good years are their bad ones.
- **Wants / fears:** to make something nobody needs / his son being proud of the business.
- **Look:** heavy shoulders, thin legs, one thumb flat at the tip, wood chips in his hair. Acorn tan under acorn dark. **Key shape:** a long board carried **level** on one shoulder, with three hoe blades still joined in a row. Such uncut rows are a real find [R].
- **Habit:** knocks on posts, doors and once an official's stool, listening for rot.
- **Ties:** sells the Eaves handles and bars, and knows what they are for. Carved Yomogi a fine crutch. Whittles tops for Komori.
- **Runs / swings:** turns to look, and the board blocks the lane / studies the scabbard's wood before he remembers to be afraid.
- **Line:** "Good hoe. I hope I never see you again."
- **Rain and night:** carries the board like a roof, and children walk under it / one last tap on the doorpost.
- **After:** stakes instead of hoes. He has stopped knocking on things.

### Machi 待ち, "waiting": guardian's mother, mat weaver
- **Who:** woman, 58, step 5. Daughter-in-law, two grandchildren. Home: `E_HouseMidHood_00`.
- **Contradiction:** proud of her son in public; privately hopes he is bad at his job and gets sent home.
- **Wants / fears:** to hear him snore again / the ration basket coming back empty.
- **Look:** small, straight-backed, hair folded flat. Leaf-green jacket, pleated skirt to the ankle, dusk-purple band. **Key shape:** hugs a rolled sleeping mat taller than she is, like someone dancing with a post.
- **Habit:** beats the mat each evening, smells it, rolls it up again.
- **Ties:** refuses the Eaves, who watch her door anyway; that makes her furious. A little jealous of Ninai, whose burden at least comes home.
- **Runs / swings:** calls her son's name, then points the wrong way / stands the mat between the blade and the grandchildren.
- **Line:** "If you meet him, he's the one with the ears. Don't hurt the ears."
- **Rain and night:** the mat comes in before she does / a lamp in the window, always.
- **After:** the mat lies unrolled, and a child from the Breach sleeps on it.

### Wakachi 分ち, "sharing out": butcher
- **Who:** man, 55, step 3. Wife, mother-in-law, three sons; his brother sells mended tools next door. Home: `E_HouseLong_01`. **Everyone greets him first.**
- **Contradiction:** divides meat to a hair's breadth for the whole street and can't decide anything for himself.
- **Wants / fears:** to be disliked by somebody, honestly / the day there isn't enough to cut.
- **Look:** broad, soft-voiced, neat hands. Acorn tan with a dark apron. No blood on him. **Key shape:** a wide round board on his head, leaf parcels hanging all round its edge: a walking parasol.
- **Habit:** moves one sliver from parcel to parcel, steps back, moves it again.
- **Ties:** pays the Eaves in meat and is grateful for one thing they did. Clean shoulder blades go to Okibi. He sold Nagori a piece of boar and has never mentioned it.
- **Runs / swings:** "Mind the board!", and people look / puts his knife down, edge towards himself, and waits.
- **Line:** "Take the bigger one. No. They're the same. Take it."
- **Rain and night:** people shelter under the board / embers glow behind the butchery.
- **After:** one parcel, cut into forty. He has nailed the gang's hole shut: he finally decided.

### Ninai 担い, "carrying": porter
- **Who:** woman, 33, step 2. Lives with her sister's family. Home: `W_HouseSmall_00`.
- **Contradiction:** can carry anything and can't put anything down. Walks bent even without a load.
- **Wants / fears:** to be carried somewhere, once / stopping.
- **Look:** the biggest person in the market after Omoshi. Strap across the forehead, bare calves, acorn tan with three patches. **Key shape:** a back-frame loaded higher than her head.
- **Habit:** counts her steps aloud.
- **Ties:** hides and feeds Komori. Carries Mukashi, who picks the way. Took home the doors of families who were moved out. Owes the Eaves, works it off in loads, and wants the bars back. Leaves Yukue half her meal without a word.
- **Runs / swings:** makes a gap just wide enough / turns so her body is between the blade and whoever she carries.
- **Line:** "He's lighter than salt and he complains more."
- **Rain and night:** the load gets the cape / sits against a wall with the frame still on.
- **After:** carries people in from the Breach, one after another.

### Komori 籠り, "shut away"; the same character means basket: the child nobody counted
- **Who:** girl, 9, step 1. Lives behind Ninai's. Den: `W_ShedLow3x2_16`. Nagori is her father.
- **Contradiction:** longs to be noticed and is brilliant at not being found.
- **Wants / fears:** for someone to look for her until they find her / that Nawate learns to count her.
- **Look:** cropped hair, missing tooth, scabbed shins, a cut-down adult garment in worn hemp. **Key shape:** a big upside-down basket with two bare legs.
- **Habit:** scuttles, stops, becomes a basket.
- **Ties:** sorts what the street drops and swaps it. Sits near her father's swept ground, as close as the rule allows. Tsubute has noticed the legs and told nobody.
- **Runs / swings:** runs alongside, delighted / drops flat and doesn't move for a long time.
- **Line:** "You breathe too loud. I can teach you."
- **Rain and night:** the basket drips / one lamp-coloured crack between two baskets.
- **After:** the basket hangs on a nail. She has stopped hiding, and teaches the Breach children how.
- **Why she matters:** the heroine survived by hiding and is ashamed of it [R]. Komori thinks hiding is the best skill in the world.

### Mukashi 昔, "long ago": storyteller
- **Who:** man, about 80, can't walk, step 2. Home and audience: `W_LeanTo3x4_03`.
- **Contradiction:** the ring's memory, and he changes the endings when his listeners look tired.
- **Wants / fears:** to hear a story he doesn't know / telling the true one by accident.
- **Look:** thin, large ears, faded tattoo lines from forehead to cheek, out-of-date bast wrap. **Key shape:** seated, a long flat zither across his knees: a low wide T.
- **Habit:** plucks one note whenever a guardian passes. He says it is a cramp.
- **Ties:** chooses the route when Ninai carries him. Tells the story of how the Eaves began; each year the monster gets smaller and the bill bigger. Argues with Yomogi over who gets the crowd.
- **Runs / swings:** plays faster, in time with her feet / stops in the middle of a word.
- **Line:** "It was a marten, big as a storehouse. Or it was sorry. I forget."
- **Rain and night:** the best trade of the day; everyone needs a roof / plays to one sleeping child.
- **After:** tells stories to people with their eyes shut. He only ever knows a garbled version of the sword's tale, so nothing is given away.
- **Evidence:** clay figures play the zither on their knees [A: [Kyoto National Museum](https://www.kyohaku.go.jp/eng/collection/meihin/kouko/item05)]. Early reciters performed **without** music [A: [kotobank 語部](https://kotobank.jp/word/%E8%AA%9E%E9%83%A8)], so joining the two is ours.

### Nagori 名残, "what is left behind": the abstainer
- **Who:** man, 36, step 1. Once a farmer. He missed his dues twice, lost his house, and took the only work left: carrying other people's danger. If the overdue salt porters come home he earns a year's rice and his place back. Home: `E_HouseSmallLow_00`.
- **Contradiction:** the loneliest man in the ring and its best company. He has already cheated once, with a piece of boar.
- **Wants / fears:** a bath / that the boar counted.
- **Look:** lean, bright eyes. Once-good straw yellow gone to river mud. **Key shape:** a huge matted cone of hair, wider than his shoulders, on empty swept ground.
- **Habit:** ties one knot a day in a cord that is already far too long.
- **Ties:** Komori sits at the edge of his circle. Okibi brings meatless food and scolds him. The ox next door licks his hand.
- **Runs / swings:** waves / the only person who doesn't step back, because nobody may stand near him anyway.
- **Line:** "Don't come closer. Not for you. For them."
- **Rain and night:** stands in the rain with his mouth open; it isn't washing if it just happens / watches the east end of the ring street, where salt comes from.
- **After:** the cage is open, the hair is cut, and a child's footprints cross the circle. Nobody gives the same explanation.
- **Evidence:** while others travelled, one man was kept unwashed, uncombed and off meat, and was blamed if harm came [A: Wei Zhi]. Moving him from sea to road is ours. People keep their distance out of **fear for the porters**, never disgust.

### Okibi 熾火, "embers under ash": bone reader
- **Who:** woman, 71, widow, step 3. Her husband's old hunting dog. Home: `E_HouseSmallGrass_03`.
- **Contradiction:** tells everyone her ash is useless, and it is the only ash that works.
- **Wants / fears:** to bury her dog the old way / that someone thanks her aloud.
- **Look:** bent, wide hips, strong hands, one front tooth missing. Worn hemp under a grass cape. **Key shape:** a grass-cape triangle with a long ladle over the shoulder.
- **Habit:** knocks ash from the ladle on each step: one tap for most doors, two for families behind on their dues.
- **Ties:** bones from Wakachi, essence from Tamoto. Pays the Eaves in ash, always a little short, and they know.
- **Runs / swings:** sweeps ash over her footprints / looks at the sword, not at her.
- **Line:** "It's only ash. Say that. Say it back to me."
- **Rain and night:** the cape sheds water like a thatch / a small red glow under the bones.
- **After:** two taps for every door until the ladle is empty. There is a small mound under the big tree.
- **Evidence:** reading scorched shoulder blades is attested, mostly earlier than our houses [A: [Tottori](https://www.pref.tottori.lg.jp/secure/1233485/13bokkotu.pdf)]. So hers is a dying craft. The missing tooth echoes a 4th-century burial read as mourning [A: [Rekihaku 939](https://rekihaku.repo.nii.ac.jp/records/939)].

### Somegi 染木, "dye-wood": dyer
- **Who:** woman, 33, step 2. Husband, one daughter. Home: `W_HouseSmallTall_01`. She has missed one payment. A second moves the family out.
- **Contradiction:** has pinned up every failure she ever made and can't bear to sell the good ones.
- **Wants / fears:** the one colour she has never got right / Nawate stopping at her door.
- **Look:** lanky, one arm stained yellow, the other near black. Straw yellow over walnut. **Key shape:** a three-metre pole with a long wet strip flying from it.
- **Habit:** walks her cloth dry, up and down the same lane.
- **Ties:** Yomogi is her brother. Her rice jar fills itself at dusk and she pretends not to know. The Eaves covered her missed payment, and she is honestly grateful. Next season she owes both.
- **Runs / swings:** the strip swings round after the heroine and gives her away / hides behind her own cloth, feet showing.
- **Line:** "That one's nearly it. They're all nearly it."
- **Rain and night:** everything comes in at once, shouting / drips.
- **After:** the vats are cold. The gap on her wall is filled.
- **Respect:** nobody remarks on her hands or the smell. Later dyers suffered real discrimination [A: [kotobank 青屋](https://kotobank.jp/word/%E9%9D%92%E5%B1%8B)].

### Migiwa 汀, "water's edge": cormorant fisher
- **Who:** woman, 41, step 3. Lives with her deaf uncle; they talk with their hands. Home: `W_RiverHouse_00`.
- **Contradiction:** lives over the river and can't swim. Only the birds know.
- **Wants / fears:** the third bird back / the step off the last plank.
- **Look:** wiry, sun-creased, one-shoulder bast wrap with a wet hem. **Key shape:** a T-shaped perch on her shoulder, two cormorants on it with their wings open.
- **Habit:** stretches her arms to copy the birds, one beat late.
- **Ties:** refused the Eaves, so they took one of her birds. Teaches Komori the hand signs.
- **Runs / swings:** looks away at the water / the birds scream, and she hushes them instead of calling anyone.
- **Line:** "Under the bridge you ring like a pot. Left side's quieter."
- **Rain and night:** the only one pleased by rain / one torch at the water line.
- **After:** stands waist-deep holding a rope, passing children across.
- **Evidence:** cormorants with belled collars are attested as a **chief's** display [A: [Takasaki](https://www.city.takasaki.gunma.jp/uploaded/attachment/1130.pdf)]. A poor woman living from them is ours.

### Kamebe 瓶辺, made up, "by the jar": brewer · *cut first*
- **Who:** man, 41, step 3. Home: `E_HouseSmallOld_02`.
- **Contradiction:** makes the ring's best drink and hasn't touched it in six years.
- **Wants / fears:** to be asked how he is, before the cup / an evening with nothing to stir.
- **Look:** big arms, pink-tired eyes, damp hair. Worn hemp, dark apron. **Key shape:** a wide jar on his hip and a long paddle upright.
- **Habit:** lays an ear on the lid and listens.
- **Ties:** the Eaves drink on credit. The next-door dues-keeper complains of the smell and stays for a cup.
- **Runs / swings:** covers the jars / covers the jars.
- **Line:** "Listen. That one's nearly talking."
- **Rain and night:** the lids lift more / the busiest step in the lane.
- **After:** the jars are dry, and children sleep in the big ones.

### Hazuna 端綱, "halter rope": stable keeper
- **Who:** woman, 38, step 2. Lives alone beside three horses that belong to **the order**. Home: `W_HouseSmallTall_00`.
- **Contradiction:** her horses eat better than her street, and she weighs out their salt in front of beggars.
- **Wants / fears:** to ride one, once / a horse going lame, which would be her debt.
- **Look:** long-legged, quiet, straw in her hair. Leaf green faded, short hem. **Key shape:** a fodder bundle on her head, wider than her shoulders, and a halter coil at the hip.
- **Habit:** breathes out through her nose before she speaks.
- **Ties:** Yomogi plaits halters for her. Each horse took the work of three porters, and Ninai knows which three.
- **Runs / swings:** talks to the horses, not to her / stands between the blade and the nearest horse.
- **Line:** "Walk behind her and talk. She likes to know where you are."
- **Rain and night:** the horses are dry; her own roof leaks / sleeps against the stall wall, by a hole at pillow height.
- **After:** two stalls empty. The last horse carries children instead of rice.

### Hanagi 鼻木, "ox's nose ring": cattle keeper
- **Who:** man, 49, step 2. Minds two oxen rented from **the clan heads**, as the hoes are. Home: `E_HouseSmallGrass_00`.
- **Contradiction:** gentle with animals, curt with people. Hires strength out by the day and has none left.
- **Wants / fears:** to own one calf / the clan heads calling the oxen back.
- **Look:** stooped, thick neck, square beard. Acorn dark, patched. **Key shape:** a long goad held level, and a broad ox behind him.
- **Habit:** apologises to the ox, never to people.
- **Ties:** hauls logs for Masame. Pays the Eaves, because one man can block the lane and stop an ox. He hung their cord on the ox's rope instead of his bar, and is ashamed of it.
- **Runs / swings:** "Slow. He doesn't like fast." / puts his hand over the ox's eye.
- **Line:** "He did the work. I only held the rope."
- **Rain and night:** gives the ox the cape / two sets of breathing behind one wall.
- **After:** one ox has been called back. A family sleeps in the empty half.

## 4. Three people without a door

![The homeless](townspeople/homeless_front.png)
Yukue, Yomogi, Hineri with her baby.

**The gap they live in:** dues are counted by door. No door means no dues, no guardian, and nothing for the gang to sell. They are the only people in the ring who owe nobody rice, and it is not freedom. Each is here by a **decision**.

**Rules:** no filth, sores, weeping or bowls pushed at the camera. Cloth is mended, and every spot is chosen and kept. Nobody mocks the leg. The baby is never in danger, silent or lost. No fight can reach any of them: Yukue sits 10.8 m from the nearest toll point and the other two more than 20 m.

### Yukue 行方, "whereabouts": the man who won't give his name, about 50
People call him by the first thing they asked him.
- **Place:** in the shed by the outer gate, E (6.1, 155.6). He is the first person she sees.
- **What we hint, and never confirm:** he is the one survivor of the missing salt party. He dropped his load and ran. The porters are counted as dead, and a dead man owes nothing. If he says his name, his family owes for the salt and Nagori is blamed for the rest.
- **Contradiction:** he hides where everyone passes. But **salt never comes in by this gate**; it comes round the ring from the east. So it is the one gate where no porter will know him.
- **Wants / fears:** to hear that the others arrived / to be thanked for surviving.
- **Look:** tall, folded small. River mud under a good faded-green cape `#6F7040`. **Key shape:** a tent: the cape pulled over his knees, head out at the top. Close up, a strap has left a smooth band across his forehead.
- **Prop:** a coiled carrying strap, oiled and never used.
- **Habit:** stands up when a porter passes, then sits down again.
- **Ties:** Ninai knows a porter's forehead when she sees one. Yomogi has guessed. The Eaves tried to hire him; he only watches the gate.
- **Runs / swings:** looks past her, to see what is chasing / lifts the edge of his cape, offering the space behind him.
- **Line:** "Nobody brings salt this way. It's why I like it."
- **Rain and night:** gives the dry side to a hen / stays awake.
- **After:** the shed is empty and the strap is gone. At Nagori's circle there are two sets of footprints and a full jar of salt.
- **Root:** in a chronicle entry for 613, a prince asks a starving man's name, gets no answer, and gives him food and his own cloak [A: [vol. 22](https://zh.wikisource.org/wiki/日本書紀/卷第廿二)].

### Yomogi 蓬, "mugwort", a healing weed of waste ground: the man with one leg, 43
He begs the way other people run a stall.
- **Place:** the market corner by the lantern, E (14.3, 125). Guards pass 4.3 m away, so the gang leaves him alone.
- **Past:** hauled logs for the palisade. One rolled and crushed his foot; he lost the leg below the knee. The count gives no relief: a grown man who can't haul still counts as a grown man. **So he walked out of his sister's house to make it one person smaller.** His sister is Somegi.
- **What he does with the rice:** some goes into a jar behind her house at dusk.
- **Trade:** a verse about you for food, a handful of rice or a pinch of salt. Generous people get a good one; mean people get an accurate one. Two 8th-century "beggars' songs" are long, witty performances [A: [*Man'yōshū* 16](https://ja.wikisource.org/wiki/万葉集/第十六巻)].
- **Contradiction:** jokes about everything except the log.
- **Wants / fears:** to be paid, not pitied / that Somegi makes him come home.
- **Look:** strong shoulders, broad grin, seated high like a shopkeeper. Worn ochre `#A08A66`, hem pinned neatly. **Key shape:** a Y: a forked-branch crutch planted beside him, taller than his head when he sits, with a sprig of mugwort in it.
- **Habit:** scores passers-by with pebbles in two rows. He won't explain the rows.
- **Ties:** Masame carved him a beautiful crutch; he uses it to prop up his awning. He knocks twice when guards come, and sells the same warning to anyone.
- **Runs / swings:** calls out a score / raises the crutch in the same guard, perfectly serious.
- **Lines:** "I've one leg and no door. What exactly would they protect?" · **"A pinch of salt. The horse gets a dish."**
- **Rain and night:** half price / sleeps sitting up, crutch across his lap.
- **After:** points Breach families to dry places with the crutch. Nobody gives him orders. The fine one is under someone else's arm.
- **Rule:** the jokes are his, never about him. He is never secretly faking.
- **Evidence:** we found no early Japanese crutch or wooden leg, so his is **invented**. Healed loss of a foot is known from ancient China [A: [Archaeology](https://archaeology.org/news/2024/05/19/240520-china-punitive-amputation/)], used here only to show that people lived for years with it.

### Hineri 捻り, "a pinch, a twist": the potter with her baby, 24
She has opinions about your bowl.
- **Place:** the lean-to near the shrine and the giant well, E (−8, 115.9). She chose it: wet clay, clean water, guards within earshot.
- **Past:** the best potter in the ring, and never the owner of a workshop. Her husband's household missed twice and was moved out at dawn. She had given birth four days earlier. They **agreed** that she would stay where a newborn could live. He is alive beyond the gate, and their door hangs on Ninai's wall.
- **The baby:** a boy of five months, fat and loud. She won't say his name, because names get counted.
- **Contradiction:** needs everyone's help and can't stop correcting them. She swaps and won't take gifts, so people ask for pots they don't need.
- **Wants / fears:** one firing in a proper mound, with her own mark on the pots / Nawate learning to count to two.
- **Look:** small, quick, clay to the elbows. Clay brown `#7A6248`, pale baby wrap. **Key shape:** a double curve: the baby high on her back, a board of tiny pots held out in front.
- **Habit:** picks up strangers' pots, looks inside, sighs.
- **Ties:** Omoshi of the Eaves brings firewood; she tells him his knots are a disgrace, and he practises. Okibi leaves ash round the mat, unasked. Ninai offered a roof, but two uncounted children in one house would have endangered Komori.
- **Runs / swings:** turns so the baby is behind the post and keeps working / picks up the heaviest pot and stares.
- **Line:** "He's called Mind-Your-Business. I'm Hineri. Who made that cup?"
- **Rain and night:** the pots come in first, and she complains about it / banked coals in a cracked jar.
- **After:** a man sits beside her, holding the baby badly, and she is correcting him. **It is the ring's one plainly good thing after the midpoint.**
- **Evidence:** a clay figure carries a sleeping child on her back, one hand under it [A: [Shimotsuke](https://www.city.shimotsuke.lg.jp/manage/contents/upload/653f120d89403.pdf)].

**Why there are homeless people and thieves at all:** the chronicle for 626 puts hunger, nursing mothers dead by the road, and robbery that could not be stopped into one passage [A: vol. 22, above].

## 5. Ten background types

![Ten types](townspeople/types_front.png)
In the order of the table.

| # | Type | Step | Outline | Loads (pick one) | Habit |
|---|---|---|---|---|---|
| 1 | Porter | 2 | Bent, load above the head | Salt jars, firewood, bundles | Shifts the strap |
| 2 | Water carrier | 2–3 | Very upright, jar on head | Jar, or gourds on a pole | Turns the whole body, never the head |
| 3 | Shopper | 3 | Full garment, one hip out | Basket, bolt, live hen | Weighs things by hand. **The pickpocket is this type with a basket that stays empty** |
| 4 | Stall seller | 3 | Seated triangle on the plank bed | Salt pot, ladle | Breaks salt, straightens rows |
| 5 | Field hand | 2 | Shallow cone hat, tool on shoulder | Iron hoe, wooden hoe, or a bare handle: that shows the debt | Scrapes mud off one foot with the other |
| 6 | Maker | 3–4 | Two layers, sleeves tied up | Clay, yarn, reed, net | Works while walking |
| 7 | Carer with baby | 2–3 | Hump-backed | Baby plus water or yarn | Bounces even when the baby is gone |
| 8 | Elder | 2–3 | Forward curve and stick | Small bundle | Inspects everyone's work |
| 9 | Fallen family | 1 | Narrow, mat over the shoulders | Everything they own | Follows the last sun |
| 10 | Official or servant | – | Upright pale block | A measure or a tally | People step aside for them |

**Mixing rules**
1. Pick load first, then outline, hem, hair, and colour last. Fog removes colour first.
2. Nobody within 10 m shares both load and hair.
3. Each type gets two heights, two builds and a mirrored copy.
4. Types never borrow a named person's key shape.
5. Men and women do every job.

**Evidence:** jars carried on the head have a clay figure behind them [S]. We found nothing dated for the shoulder pole, back-frame or forehead strap, so those are **unproven**. Commoners stepping off the road for the great is attested [A: Wei Zhi].

## 6. Who is on screen
Still **25 people** per section.

**In place (10):** Tamoto, Wakachi, the salt seller, Mukashi, Machi, Nagori, Okibi, Yukue, Yomogi, Hineri with the baby.
**Walking (15):** Nawate, Masame, Ninai, Komori, 2 shoppers, the pickpocket, 1 porter, 1 water carrier, 1 official, and 5 of the gang. Some of those five mostly stand still, but they come out of the walking number.

| When she is near | Comes in | Goes out |
|---|---|---|
| The river or west lanes | Somegi, Migiwa | Shopper, salt seller |
| The gang's house | Tanomi, Masukaki | Shopper, porter |
| The stable or the cattle | That keeper | Water carrier |
| The brewer's | Kamebe | Shopper |

Swap only out of sight. Animals are extra, and what they cost is unmeasured.

## 7. Animals

![Animals](townspeople/animals.png)

| Animal | Whose | Notes |
|---|---|---|
| Horses, 3 | The order's; Hazuna minds them | About **127 cm at the shoulder**, from a 5th-century skeleton [A: [Osaka](https://www.pref.osaka.lg.jp/o180150/bunkazaihogo/maibun/23-1sitomiyaumadokou.html)]. Big head, thick neck, short legs. Halter and pack frame, never riding gear |
| Oxen, 2 | The clan heads'; Hanagi minds them | 115–125 cm, narrow-hipped, horned, near black, guided by today's [Mishima cattle](https://en.wikipedia.org/wiki/Mishima_cattle). Cattle and horses arrive about the mid-5th century and mostly belonged to the powerful [A: [Kobe Shimbun](https://www.kobe-np.co.jp/news/sougou/202101/0014034923.shtml)] |
| Pig, 1 | Wakachi | Dark, bristly, long-nosed, close to a boar |
| Cormorants, 2 | Migiwa | A third is held by the gang |
| Two sleeping dogs | Machi, Ninai | Built already [R]. The test wants exactly two nodes named `dog_*` |
| Old hunting dog | Okibi | Needs another node name |
| 16 hens, 4 cocks | Nobody's dinner | Built already [R]. Early hens don't seem to have been food [A: [Frontiers](https://www.frontiersin.org/articles/10.3389/feart.2023.1104535/full)] |
| Small silent bird | Nagori | In a cage; open after the midpoint |
| Rat snake | Nobody | In `E_Storehouse_12`. The keeper leaves it an egg and calls it "the honest one" |

- **No cats.** The spirit is the only cat anyone sees.
- **No beef.** An edict of 675 banned eating cattle and horses [A: [vol. 29](https://zh.wikisource.org/wiki/日本書紀/卷第廿九)]. Wakachi works boar, pig and deer.

## 8. Five customs
One per view, and never explained in dialogue.
1. **Two taps of ash.** Grey on most steps, a faint glint on a few. The glint is burnt essence, which is illegal. The sale is never shown.
2. **Keeping the door.** A neighbour takes in the door of a family that was moved out, and knocks on it once a day.
3. **Say one fewer.** Nobody says aloud how many live in a house. Officially so monsters can't count them; in truth so Nawate can't.
4. **The wrong crow.** When a cock crows at the wrong hour, the whole street goes silent until it crows again. Needs sound.
5. **Capes stay outside,** and some homes hang one too many. Entering a house in a cape was taboo [A: [kotobank 蓑](https://kotobank.jp/word/%E8%93%91)]; our reason, that whatever followed you is still holding it, is ours.

## 9. Respect
- **Butchers and dyers** were shunned in later centuries. Here they are greeted first and eaten with. Never filthy, never a joke about hands or smell. An early chronicle has an official meat-preparers' group [A: [vol. 14](https://zh.wikisource.org/wiki/日本書紀/卷第十四)].
- **Disability** is never a scare, a trick or a punchline. Mukashi chooses the way; Yomogi owns his jokes.
- **Poverty** is a decision someone else made, not dirt.

## 10. Readability tests

![black fill](townspeople/people_sil_front.png)
Black fill, front.

<img src="townspeople/people_sil_155.png"> <br>
**155 px**, the size of someone she is locked on to.

<img src="townspeople/people_fog_44.png" style="image-rendering:pixelated"> <br>
**44 px in fog**, 30 m away.

![check sheet](townspeople/check_front.png)
Check sheet: heroine A5, the three guardians, then Ninai, Nagori, Okibi, Nawate, Machi and a Bar from the gang.

**What the tests say**
1. **All fifteen can be told apart in black at 155 px.** The weakest are Tamoto (the neck roll only thickens the shoulders) and Nagori (the hair reads as a hood).
2. **At 44 px in fog** the load survives and the body doesn't. Nobody is mistaken for the heroine or the mirror-priest. The Bar reads as a cross, the shield-bearer as a block.
3. **Nothing red is worn and no hem touches the ground.** The script stops if either happens.
4. **Standing bodies stay within 0.36 m** of their centre, inside the 0.40 m hurtbox, without counting loads and busy arms. Seated people take up to 0.55 m.
5. **Changed after looking:** Machi's mat hid her face, so she now hugs it at a slant. Masame's board hid his head, so he is shown from the other side.
6. **Not tested:** evening light, the paint filter, movement, and several people together.

![Komori with the basket pushed up, and the animals beside a man](townspeople/animals.png)

## 11. Still open
- Can townspeople see the cat?
- Somegi might recognise the heroine's red. Left out, because it would fix where her family came from.
- Three dues-keepers with twelve cords each cover 36 of 54 homes. Simplest answer: the others live in the next section.
- Why burnt essence keeps monsters off must still agree with the cat's lore.
- Someone aged 15 to 25 who is about to join the order is missing, apart from Tsubute.
- **Before anyone models these people, ask Humaira.** Characters are A's work.
