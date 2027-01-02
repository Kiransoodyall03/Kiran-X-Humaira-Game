# City districts and economy (plan)

Owner: P (Kiran) · Date: 2026-12-16 · Status: **PLAN ONLY, nothing here is built** except the greyboxes of the Great Market, the Breach and the Killing Ground (see [CITY](../../CITY.md)).
Decisions come from 16 questions answered by Kiran: [ECONOMY_GRILL.md](ECONOMY_GRILL.md). Lines marked _(proposal)_ were filled in by P and not asked one by one. Humaira hasn't been asked about any of it. All names are working labels, not final (`NAMING.md`).

## 1. The idea in five lines
1. **Safety costs rice.** The guardian order protects people who pay. The more a family pays, the nearer the middle it may live.
2. **Rice needs iron.** The clan heads own all iron and only rent it out. No hoe, no harvest.
3. **So one bad year pushes a family outward,** and the houses show it.
4. **Order and clans need each other** and both squeeze the same people. Nobody is a pure villain.
5. **The twist breaks it.** The sword the order kept hidden was drawing the monsters that everyone was paying to be kept safe from.

The economy decides what stands where, who is there and what is being carried. It does not run as a simulation.

## 2. How goods move

```mermaid
graph LR
  subgraph Outer
    P[Paddies] ; K[Killing Ground] ; B[Breach]
  end
  subgraph Common
    F[Forge Row] ; M[Great Market]
  end
  subgraph Officials
    W[Weighing Court] ; I[Iron House]
  end
  P -- rice dues --> W
  W -- rice rations --> S[Stronghold]
  I -- iron bars --> F
  F -- rented hoes --> P
  P -- rent in rice --> I
  P -- pigs fed on husks --> K
  K -- meat, hide, glue, bone --> M
  F -- mended pots and blades --> M
  M -- cloth, salt, baskets --> P
  M -- waste and scraps --> B
  B -- broken iron, sorted scraps --> F
  K -- best cuts --> W
```

**Who is owed what:** the order takes rice as *dues*; the clans take rice as *rent* on iron. Both end up in raised storehouses in the Officials' ring, with different seals on the doors.

### One family's year _(proposal, invented numbers)_
In baskets of rice:

| | Normal year | Bad year |
|---|---|---|
| Harvest | 40 | 28 |
| Eaten | −20 | −20 |
| Seed kept for spring | −3 | −3 |
| Rent on one iron hoe | −6 | −6 |
| Dues for protection | −10 | −10 |
| **Left over** | **+1** | **−11** |

One basket of spare in a normal year, and eleven short in a bad one. That's the whole tragedy. It should be readable on a tally board in the Weighing Court.

### Falling outward
Good house → small house → patched house → pit house → shack.
1. Short on dues or rent: the family sells cloth, then the pig.
2. Still short: the hoe goes back to the Forge Row. Next year they farm with wood and harvest less.
3. Missed dues twice: the order moves them one ring out.
4. In the Breach nobody pays, so nobody protects them.

Going inward is possible but rare: marry in, or have a child join the guardians. The families' row in the Common ring shows this.

### What people pay with
Goods for goods, in standard measures you can see on every stall: a **basket** of rice, a **bolt** of hemp cloth, a **jar** of salt, a **bar** of iron. Never coins. First-guess values: 1 bolt = 4 baskets, 1 jar of salt = 2, 1 bar of iron = 30.

**Spirit essence** is what's left of a dead monster. People burn a pinch to keep monsters off for a night, so a family with essence can sleep without paying dues. That makes it precious, and makes trading it outside the order illegal.
_(proposal)_ Why essence repels but the sword attracts: burning essence smells of a *dead* monster; the cat smells *alive*. This must be agreed with the cat's lore before it is used in any text.

## 3. Same needs, different wealth
Every section meets the same needs. This table is the kit: the function stays, the piece changes.

| Need | Outer (ring 4) | Common (ring 3) | Officials (ring 2) | Stronghold (ring 1) |
|---|---|---|---|---|
| **Butcher** | A hook on a post; offal, birds, river eels | Open-fronted shed, smoke rack, hides drying behind | Meat hall: hung boar and deer, a cook, guards | Carried in, already cut |
| **Market** | Mats on the ground; swap, no measure | Stalls in rows, with a tower where officials check the measures | None: goods are delivered | None |
| **Single stalls** | One person, one basket | Pots, cloth, salt, baskets, mended tools | A tally desk | None |
| **Rice** | Wild grains, husks, thin gruel | Rationed, kept in jars | Raised storehouses, sealed | Ration store |
| **Water** | Downstream river, ditches | Shared wells and the river steps | Own wells, spring jars | Covered spring |
| **Fire** | Scrap wood in a pit | Hearths, kilns, forge | Charcoal, no smoke | Lamps and torches |
| **Mending** | Everything, by hand | Potter, weaver, smith, basket maker | Servants | Armoury |
| **Best home** | Pit house | Long house, small house | Raised hall in a fenced compound | The great hall |
| **Poor home** | Patched pit house | Grass-wall or patched small house | Servants' long house | Guards' long house |
| **Poorest home** | Shack: poles, mats, broken boards | A lean-to against a wall | A mat in the storehouse's shade | None |
| **Worship** | A rope on a tree, a bowl | Small roadside shrine | Clan shrine | The sword's shrine |
| **Waste** | Where everyone's waste ends up | Pits, pigs | Carried out before dawn | Carried out |

**Butchers:** respected, because they feed people, and poor, because of debt. Nobody calls them unclean: real discrimination in Japan grew around this trade.

## 4. The whole city: 17 sections
Bearings are clockwise from north (river in at the north, out past the south-west). The existing greybox fixes the Great Market at 150–210°. Sections in neighbouring rings are offset where they can be, so gates don't line up.

![Map of the 17 sections](districts_map.png)

| # | Ring | Bearing | Section | What defines it | To build? |
|---|---|---|---|---|---|
| 1 | Outer | 120–180° | **The Breach** | Shacks, scraps, broken fence | **Yes (greyboxed)** |
| 2 | Outer | 180–240° | **The Killing Ground** | Pigs, butchers, hides, glue | **Yes (greyboxed)** |
| 3 | Outer | 240–300° | Kiln Field | Clay pits, pot kilns, orange glow at night | Skyline |
| 4 | Outer | 300–360° | Timber Landing | Logs floated down, carpenters, fresh sawn wood | Skyline |
| 5 | Outer | 0–60° | Near Paddies | Clean water, best fields, families who still pay | Skyline |
| 6 | Outer | 60–120° | Far Paddies | Tired soil, wooden tools, refugees working others' land | Skyline |
| 7 | Common | 150–210° | **The Great Market** | Stalls, measures, storehouses | **Yes (greyboxed)** |
| 8 | Common | 210–270° | **The Forge Row** | Iron, charcoal, tool rental | **Yes** |
| 9 | Common | 270–330° | Weavers' Rise | Hemp, looms, madder-red cloth drying | Skyline |
| 10 | Common | 330–30° | Upper Wells | Water carriers, steamed rice, brewing | Skyline |
| 11 | Common | 30–90° | Porters' Yard | Salt, dried fish and shells carried from the coast | Skyline |
| 12 | Common | 90–150° | Guardian Families' Row | Wives, husbands and children of guardians; tidy, frightened | Skyline |
| 13 | Officials | 150–240° | **The Weighing Court** | Rice weighed, stored, owed | **Yes** |
| 14 | Officials | 240–330° | Iron House | The clan heads' compound, iron bars under guard | Skyline |
| 15 | Officials | 330–60° | Council Hall | Meetings, banners, gifts | Skyline |
| 16 | Officials | 60–150° | Envoys' Court | Guests from other lands, bronze, fine cloth | Skyline |
| 17 | Stronghold | all | **The Stronghold** | The order, the shrine, the sword's empty place | **Yes** |

"Skyline" means rooftops, smoke, colour and sound from afar, no collision (`city_silhouette.tscn` grows to show them).

**How the six connect.** The Breach faces the Market's outer gate and can't go in. There are two ways up:
- **Bold:** Breach → outer gate → Great Market → middle gate → Weighing Court → Stronghold.
- **Hidden:** Breach → Killing Ground → over the slag bank → Forge Row → the charcoal carriers' door → Weighing Court.
- **Wet:** Killing Ground → up the river bed → Great Market, then on under the water gate → Weighing Court.

The ring street joins the Forge Row to the Market, so the Market becomes the hub and keeps its existing shrine.

## 5. The six built sections
People per section: 15 walking, 10 in place, shown only for the section she is in. Building counts are first targets for the greybox. The Breach and the Killing Ground were built with more homes than listed (99 shacks and 17 pit houses; 31 pit houses), because the listed numbers left the lanes looking empty.

### 5.1 The Breach (Outer, poorest)
*You're past the edge of what anyone protects.* Grey mud, smoke from wet wood, dogs.
- **Work:** sorting the city's waste. Broken pots become floor, bones go to the glue pots, iron scraps are hidden and sold to the Forge Row.
- **Buildings (about 42):** 26 shacks, 10 patched pit houses, 3 windbreaks with shared fires, 1 hook-and-post butcher, 1 rope-tree shrine, 1 empty guard post. Plus the 12 m gap in the palisade.
- **Walking:** 5 scrap pickers, 4 water carriers, 3 children, 2 mothers, 1 man who patrols because no one else does.
- **In place:** 4 beggars by the outer gate, 2 old people at a fire, 2 sorting scraps, 1 sick person, 1 **scrap picker (trader)**.
- **Stealth and danger:** almost no guardians. Monsters come through the gap, so this is a fighting section. Shack roofs won't hold her: there is no high route, only lanes and mud.
- **Trader, the scrap picker:** rumours. *Motive:* essence buys a night's safety, and the order left their family outside.
- **Story details:** a child's mat under a guard post roof; a rented-hoe tag with no hoe; pinches of essence ash on doorsteps.

### 5.2 The Killing Ground (Outer, working poor)
*Everyone eats from here and no one wants to live here.* Red-brown earth, fat smoke, flies, a dirty river.
- **Work:** pigs arrive, fattened on rice husks. Meat goes up, hides are scraped and smoked, bones are boiled to glue, blood goes into the river.
- **Buildings (about 34):** 3 butchers' sheds, 4 pens, 6 hide frames, 2 smokehouses, 1 glue shed, 2 storehouses, 12 pit houses, 4 old patched houses.
- **Walking:** 4 meat porters, 3 pig drivers, 3 hide carriers, 2 women with water, 2 children, 1 order's counter checking every carcass.
- **In place:** 3 butchers, 3 hide scrapers, 1 glue boiler, 1 old smoker, 1 beggar for offal, 1 **butcher (trader)**.
- **Stealth:** smoke hides her, pigs panic and give her away, hide frames make lanes of cover. The river bed leads under the boundary into the Great Market; the slag bank leads to the Forge Row.
- **Trader, the butcher:** stealth tools and the **hide armour**. *Motive:* the best cuts are taken as dues and their own children eat offal.
- **Story details:** two piles of meat, one large with an official's seal and one small.

### 5.3 The Forge Row (Common, indebted)
*The whole city hangs on hooks here, and none of it is owned.* Black slag, orange light, hammering.
- **Work:** iron bars come from the Iron House under guard. Smiths make and mend tools that still belong to the clans. Farmers queue to rent, return and plead.
- **Buildings (about 38):** 5 forges, 2 charcoal sheds, 1 tool hall (every hoe on a numbered peg), 1 slag bank, 2 workshops with flat roofs, 3 storehouses, 4 long houses, 20 small houses (all four kinds).
- **Walking:** 4 charcoal carriers, 4 farmers with tools, 3 smiths' helpers, 2 clan collectors, 2 children.
- **In place:** 4 smiths, 2 bellows workers, 1 clerk at the tool hall, 2 farmers waiting, 1 **smith (trader)**.
- **Stealth:** hammering covers her footsteps in a rhythm she can time. Forge light makes bright pools and deep shadow. Flat roofs give the high route.
- **Trader, the smith:** sword levels and fittings, in the evening when the clan's collectors have gone. *Motive:* debt they can never clear, and the wish to work once on a blade nobody owns. It's a crime.
- **Story details:** pegs with names scratched out; a hoe worn down to a stub and still rented.

### 5.4 The Great Market (Common, the hub)
*The last place where rich and poor touch.* Straw gold, red cloth, voices.
- **Work:** everything is swapped in the standard measures. Officials in the market tower check the measures and take a share.
- **Buildings (existing greybox):** 40 small houses, 6 long houses, 16 storehouses, 4 flat-roof workshops, 9 stalls, shrine. **Add:** 1 market tower, 1 butcher's shed, 1 potter, 1 weaver, 1 salt seller, and give the 9 stalls goods: 2 pots, 2 cloth, 2 food, 1 salt, 1 baskets, 1 mended tools.
- **People (2027-01-02, replaces the first roster):** 15 walking and 10 in place, by name, in [TOWNSPEOPLE_ROUND1](TOWNSPEOPLE_ROUND1.md) section 6. Five of the walking ones belong to [the Eaves](GANG.md), the gang that takes tolls in the back lanes.
- **Stealth:** already built: street, rooftops and river. People add a fourth problem, since some will call out if she runs, fights or draws the sword.
- **Trader:** materials and the **cloth outfit**. *Motive:* pays a share on every sale, and hers leaves no trace.
- **Story details:** two baskets that should hold the same and don't. **The dues basket holds one tenth too much** (Kiran, 2027-01-02): ten baskets make eleven, and the eleventh is the one a family had left. A few doorsteps glint with essence ash; the sale is never shown.

### 5.5 The Weighing Court (Officials)
*Too quiet, too clean, and full of food.* Pale raked ground, sealed doors, almost no smell.
- **Work:** rice is weighed, sealed and stored. Debts are cut into tally sticks, half kept here and half by the family.
- **Buildings (about 20):** 1 weighing hall, 8 raised storehouses (4 with the order's seal, 4 with the clans'), 3 raised halls in fenced compounds, 1 meat hall, 1 tally house, 2 servants' long houses, 1 clan shrine, 2 gatehouses, 1 covered well.
- **Walking:** 5 porters, 4 servants, 3 officials, 2 clan attendants, 1 child of a rich house.
- **In place:** 3 weighers, 2 clerks, 2 farmers kneeling to plead, 1 cook, 1 old official, 1 **clerk (trader)**.
- **Stealth:** wide open ground and lamps. Anyone who sees her calls a guardian. Hiding places are few: under raised floors (needs crouching), among carried loads, behind fences.
- **Trader, the clerk:** the rarest secrets. *Motive:* has counted the rice, and knows there's enough for everyone.
- **Story details:** a storehouse so full that the old rice is rotting. This is the turning point of the economy story.

### 5.6 The Stronghold (centre)
*Everything flows here and nothing comes back out.* Blue-grey, iron, bronze, undyed rope.
- **Work:** guarding. It uses rice, iron, rope and people, and makes nothing but safety.
- **Buildings (about 11):** the great hall, the sword's shrine, 4 watchtowers, 1 armoury, 1 ration store, 2 guards' long houses, 1 covered spring.
- **Walking:** mostly guardians. About 8 servants and young recruits (an exception to the 15).
- **In place:** about 4: a cook, a rope maker, an old priest, a wounded guardian.
- **Stealth:** the hardest section. No trader.
- **Story details:** the ration store is nearly empty. The order isn't getting rich; the clans hold the rice. She learns that the guardians are squeezed too.

## 6. How people react to her
One reaction with a different setting per ring.

| Ring | If they see her | If she runs, fights or draws the sword |
|---|---|---|
| Outer | Look away, go quiet | Hide indoors. Nobody calls |
| Common | Step back, whisper | Some call out; a nearby guardian comes to look |
| Officials | Call a guardian | Scream and run; guardians search |
| Stronghold | Call a guardian | Full alert |

**People can't be wounded or killed** (Kiran, 2027-01-02). If only unarmed people are in reach, she lowers the sword and they back away. The gang's thugs can be knocked down: she hits with the flat of the blade, both sides do posture damage only, and there is no deathblow. See [GANG](GANG.md), section 7.

## 7. What she trades
Essence is the only currency she has. Traders buy nothing from her.

| What | Where | First-guess price | Notes |
|---|---|---|---|
| Rumour | Breach | 5 | Marks a patrol, a way through or a danger. The cat says whether it believes it, and can lie |
| Blood bladder | Killing Ground | 10 | Draws a guardian away |
| Ash pouch | Killing Ground | 10 | Blinds for a moment |
| Smoke bundle | Killing Ground | 15 | Breaks line of sight |
| Cloth outfit | Market | Owned at the start | 0% less damage |
| Hide armour | Killing Ground | 150 | 10% less damage |
| Plated armour | Forge Row | 400 | 20% less damage, the most there is |
| Sword level 1–5 | Forge Row | 100 / 150 / 200 / 300 / 400, plus one rare material each | About +8% damage each |
| Fast, Heavy, Breaker fittings | Forge Row | 150 each | One worn at a time; Balanced is the sword today |
| Common material (iron bar, hide cord, lacquer) | Market | 25 | One is needed for each sword level and each fitting, eight in all |
| Rare secret | Weighing Court | 50 | Three in the game |

Buying everything costs about 2,500 essence, plus used-up tools. Monster rewards need to be set so that a normal playthrough earns about 80% of that: she has to choose.

**Sword rules**
- The five materials are fixed finds, one each from a major monster or a city quest. They can't be farmed, so strength has a hard limit.
- Fittings _(first guess)_: **Fast** 15% quicker, 15% less damage. **Heavy** 20% more damage, 15% slower. **Breaker** 25% more posture damage, 20% less health damage.
- No enemy levels. The parry window never changes.
- Level 5 plus Heavy is about +68% damage. Monsters late in the game must be tuned for a level 3 sword, so a player who skips upgrades can still win.

## 8. Before and after the midpoint
One switch, set by the story. Same buildings and collision; props, people and light change.

| Section | Before: evening, the system works | After: night, the system fails |
|---|---|---|
| Breach | Poor but alive | The gap is wider, half the shacks are burnt, almost empty |
| Killing Ground | Working, smoking | Pens broken open, no pigs |
| Forge Row | Queues for hoes | Making spikes and bars; all tools called back |
| Great Market | Full stalls | Stalls bare, rice at double, Breach families sleeping under them |
| Weighing Court | Calm | Crowd at the gate, storehouses still full |
| Stronghold | Disciplined | Half the guardians out on the walls |

Traders stay after the change, though one could be missing. _(proposal: the scrap picker. The player should look for them.)_

## 9. What has to be made
**Reused as is:** four small houses, long house, storehouse, flat-roof workshop, stall, palisade, gates, bridges, ramps, lantern post, crate, shrine, shortcut gate.

**New building pieces (14):** shack (3 looks), pit house (2 looks), butcher's shed, pig pen, hide frame, smokehouse, forge, charcoal shed, tool hall, market tower, weighing hall, raised hall, watchtower, great hall. The meat hall, tally house, glue shed, gatehouses and armoury are existing pieces with other props.

**Props, about 25:** well, basket, bolt, salt jar, iron bar, hoe, tally stick, seal, pot set, hung meat, hide, bone heap, scrap heap, mat, water yoke, fire pit, charcoal sack, slag, rope and others.

**People:** 2 bodies (man, woman) with swapped clothes, plus a child and an old person if affordable. About 8 idle clips and 4 walks (normal, carrying, old, child).

**Systems (P):** townspeople with paths and a reaction; essence (earn, hold, spend); trade screen; armour; sword levels and fittings as data; stealth tools; story switch for before and after. Guardian patrol and detection AI comes first, because stealth tools, reactions and prices mean nothing without it.

**Ownership:** new buildings, props and people are Humaira's area. P may model only the guardian, the four small houses and the three better-off houses ([OWNERS](../../OWNERS.md)). Each new piece needs Humaira's work or a new exception from Kiran.

## 10. Order of work
Each step is finished and tested before the next.
1. **Frame-rate test:** 25 grey people and 8 guardians in the Great Market greybox on the RTX 3050 laptop. **If it misses 60 fps, reduce the people before planning anything else around them.**
2. **Guardian patrol and detection** in the Market.
3. **Townspeople:** walking, idling, the reaction by ring. Grey bodies.
4. **Essence and one trader** (the Market), with the trade screen.
5. **Sword levels and fittings, armour,** then the combat tests and a playtest of level 0 and level 5.
6. **Greybox** the Killing Ground and Forge Row, then the Breach, then the Weighing Court, then the Stronghold. Walk each one before starting the next. _(The Killing Ground and the Breach were greyboxed early, on 2026-12-21, before steps 1–5.)_
7. **Finish the Great Market's art** as the quality bar, then the others.
8. **The "after" versions,** last.

**Cut first if time runs short:** the "after" version of the Killing Ground and Forge Row; plated armour; the Weighing Court's trader; then the Killing Ground merges into the Breach.

## 11. How to tell it works
- [ ] A new player can say which section they're in from one screenshot.
- [ ] A new player can explain why the Breach families are there, with no one telling them.
- [ ] Each of the six can be crossed by at least two routes without being seen.
- [ ] 60 fps at 1080p with 25 people and 8 guardians in the Great Market.
- [ ] A level 0 sword can still beat every monster; a level 5 sword can't win without parrying.
- [ ] Every object for sale can be traced to a section that makes it.

## 12. Not in this plan
Shopping at every stall, daily timetables, prices that react to her, house interiors, selling loot, other weapons, outfits that help stealth, disguises, coins.

## 13. Needs a decision
| What | Who |
|---|---|
| `VISION.md` says "not stats" and "not a loot game". The sword levels and armour bend both. Suggested line: *"The sword grows five times in the whole game. Nothing you can farm makes a duel easier to misread."* But armour can be bought with farmed essence, so either essence must be limited or that line must be softer | Kiran and Humaira together |
| The new art in section 9, and who makes it | Humaira; Kiran for exceptions |
| Does she lose essence when she dies? P suggests no: dying already frees the cat in the story | Kiran |
| Why essence repels monsters and the sword draws them | Kiran, with the cat's lore |
| The theft as the opening, and where the hideout is (`CITY.md` open decisions 2 and 4) | Kiran and Humaira |

## 14. Sources
- **Taxes, granaries and markets in each province, supervised by officials:** the Wei Zhi account of Japan, 3rd century, in [Tsunoda and Goodrich's translation](https://sites.pitt.edu/~annj/courses/notes/source_of_jphist.html). This is close to our Weighing Court and market tower. Historians warn that the account is [biased](https://en.wikipedia.org/wiki/Wajinden).
- **Market, market tower and storehouses for exchange goods:** [Yoshinogari](https://www.yoshinogari.jp/en/introduction/restore/kuratoichi).
- **Pigs kept alongside boar hunting:** [Yayoi meat study](https://rekihaku.repo.nii.ac.jp/records/816). How much meat people ate is disputed.
- **No Japanese coins before the late 7th century:** [Fuhonsen](https://en.wikipedia.org/wiki/Fuhonsen).
- **Not checked yet:** iron brought from the Korean peninsula, glue boiling, rented iron tools, tally sticks. Treat the last two as our inventions. All of these come from search summaries; read the originals before modelling.
- **Ours:** rings sorted by wealth, dues for protection, essence, being moved outward.
