# The Outer ring: camps in the last street

Owner: P. Asked for by Kiran on 2027-01-02; answers in [OUTER_RING_GRILL](OUTER_RING_GRILL.md). Humaira hasn't been asked: every model here is a stand-in Humaira can replace. People are **designed only**; nobody is placed yet. All names are working names and need a native check.

> **In one line:** the wall moved inward, and the people it used to protect are still here, in tents, inside what is left of their own houses.

## 1. What happened
1. This was the Common ring's last street: the same houses, the same cousins.
2. A large monster broke the palisade. The order held the next line, closed the gate behind the guardians and called it the new wall.
3. The street outside was told to wait for one night. That was four winters ago.
4. Refugees from the Far Paddies came after that, with an ox, seed rice and no door. Dues are counted by door, so the order counts nobody here.

Most families inside have a cousin outside. Nobody inside says so.

## 2. How it looks: damage you can read
| Distance from the gap | Ground | What stands |
|---|---|---|
| **0 to 30 m** | Burnt, clawed | Stakes, fire trenches, torn tents, hiding pits. Nobody sleeps here |
| **30 to 70 m** | Trodden mud, ash | Camps in rings round a shared fire, sledges, makeshift animal pens |
| **Along the Common ring's wall** | Rubble | The ruined street: wall stumps of stone and clay, black beams, tents inside the rooms |

- **Aftermath, never bodies:** three long claw marks, burnt posts, a tent pressed flat, small mounds with a stone and a cup, bandages drying on a line, an empty child's mat.
- **Nothing here is sound.** Every roof leans on something that used to be something else: a door as a wall, a sledge as a roof, a hide where the thatch was.
- **Colour:** ash, mud, smoked hide, undyed hemp. The only warm colour is fire. No red.

## 3. A camp: the unit everything repeats
Four to six tents face one fire, openings inward, backs to the gap. Each camp keeps the trade its people came with.

| Camp | People | Trade at its edge | Reads by |
|---|---|---|---|
| **Door camp**, in the ruins | Families of the old street | Mending, old iron | Tents inside wall stumps |
| **Paddy camp** | Refugees from the Far Paddies | Seed rice, one ox for hire | Animal pen of doors and thorns |
| **Shore camp** | Salt boilers from the coast | Salt by the pinch, dried fish | Racks, pots |
| **Fire camp** | The night watch | Stakes, rope, alarm boards | Stakes, lookout |
| **Hide camps**, Killing Ground | Scrapers, butchers' hands | Offal, hide, glue | Frames, smoke |

**Mini market:** five stalls where the lanes meet, each one person's whole trade on a mat under a rag: pots, food, salt, scrap, cloth. Nothing is measured. You show what you have, and the other person nods or doesn't.

## 4. Defences that half work
| Piece | How it works | How it fails |
|---|---|---|
| **Stake rows** | Slow a large monster | They are also the firewood. Each row has gaps by midwinter |
| **Fire trench** | Lit when the boards sound | Takes the fuel of three nights |
| **Alarm boards on a rope** | Wind-dried boards clatter when the rope is touched | Wind touches it too. People have stopped waking |
| **Hiding pits** | A family fits under a plank lid with mud on it | Only the children fit quickly |
| **Lookout** on a burnt frame | Sees the gap | Is seen from it |

**The mirror:** this is how [the Eaves](GANG.md) began, as neighbours who stood watch. Inside, the watch learned to send a bill. Out here nobody can pay one, so it is still only a watch.

## 5. People
Ten named. Links go to people already designed in [TOWNSPEOPLE_ROUND1](TOWNSPEOPLE_ROUND1.md).

![The ten named people](outer_ring/people_named.png)

| Name | Who | Job | Wants | Contradiction | Recognised by |
|---|---|---|---|---|---|
| **Kogare**, F 61 | Leads the night watch. Stood the first watch beside Tanomi, who now leads the Eaves | Lights the trench | One night with nothing to report | Forbids heroes, and goes out first | A smouldering rope carried in a clay pot |
| **Tsugi**, M 27 | **Hineri's husband**, who has never seen their son walk | Digs clay, fires pots in a pit | To get one good pot inside | Leaves his thumbprint in each, then tells himself nobody will look | Two clay baskets on a pole |
| **Hotori**, M 70 | Owner of the third ruin | None | To die indoors | Sweeps a floor that has no roof | Carries his door bar. There is no door |
| **Hirou**, F 12 | Scrap picker | Finds things by the gap | The other half of everything | Brave at the gap, afraid of a closed room | A sledge bigger than she is |
| **Ukon**, F 47 | Healer from the paddies | Boils and dries bandages | Salt | Will treat anyone, and remembers who never paid | Strips of cloth over both shoulders |
| **Nigari**, M 52 | Salt boiler. Knew the missing salt porters | Salt by the pinch | To be asked what he saw | Talks all day, never about that | White-crusted forearms, a flat pan on his back |
| **Uguisu**, F 19 | Lookout, deaf in one ear since the last attack | Watches the gap | Sleep | The best eyes, on the side that can't hear the alarm | Always turned half away; a whistle |
| **Ushio**, M 45 | Cousin of Hanagi, the cattle keeper inside | One ox for the whole camp | Hay | Would starve before the ox does | Walks with a hand on the ox |
| **Todome**, M 38 | Stake cutter | Points, hardens in fire | More wood | Made the stakes that killed his neighbour's pig | A bundle of points up like a crown |
| **Sabaki**, F 41 | Butcher of the Killing Ground, a trader | Cuts, and hides the best bit | Meat for her own children | Cheats the order, never a neighbour | Apron to the knee, sleeves of sacking |

![The eight background types](outer_ring/people_types.png)

**Background types:** refugee with a load, child at the fire, bandaged adult, water carrier, mat trader, watcher asleep on their feet, scraper, pig driver.

**Customs:** leave one place empty in the ring round the fire. Never count heads aloud. A new tent is given a live coal by the next one. Keep the door bar.

**Rules shared with the Common ring:** no red, no blue-grey, no hems to the ground. Wounds are shown by bandages and by how others slow down, never as a scare. Children are never in danger on screen.

## 6. What is built
**Built on 2 January 2027** in both sections of `CityOuter`, as Blender-script stand-ins.

![The lost street](outer_ring/street.png)
![Where she arrives](outer_ring/arrival.png)
![The Killing Ground's butchers](outer_ring/killing_ground.png)

- `camps.py` makes the pieces below. `trades.py` makes the older pieces that were plain boxes (shacks, pit houses, butcher sheds, smokehouses, pig pens, hide frames, guard post, heaps, the shrine's rope tree) and the ground litter.
- `layout_outer.gd` finds room for everything: about 55 fires with 185 tents, 26 ruins, 12 stalls, 7 animal pens, and the defences. It keeps clear of every lane, loop, marker, hiding place and the monster's way in. The same seed gives the same town.
- Rebuild all of it, test included: `GODOT=<console exe> bash scenes/world/city/_build/build_outer.sh`
- Taken out: every sound house and both storehouses, four in five shacks, two in three pit houses, half the heaps and windbreaks.
- Fires light the camps at night, and every other fire smokes.
- **Speed:** 4.8 ms at 1080p for the slowest of 14 views on an RTX 3050 laptop, before anybody lives there.
- **Still plain:** the people, the large monster, and the walkers' stand-ins.

| Group | Pieces |
|---|---|
| Tents | `tent_ridge`, `tent_lean`, `tent_round`, `tent_torn` |
| Camp | `camp_fire`, `cattle_hold`, `camp_sledge`, `bandage_line` |
| Stalls | `camp_stall_pots`, `_food`, `_salt`, `_scrap`, `_cloth` |
| Ruins | `ruin_corner`, `ruin_front`, `ruin_gable` |
| Defences | `stake_row`, `fire_trench`, `alarm_rope`, `hiding_pit`, `lookout` |
| Aftermath | `grave_mounds`, `claw_scar` |

## 7. What must not change
Lanes, patrols, the 15 walking loops and 10 places per section, the shortcut, the hidden routes' darkness, the monster's way in, and the closed edges. `city_outer_smoke_test.gd` checks all of them.

## 8. Sources
- **Attested:** small tents and lean-tos of poles, reed and hide are older than houses everywhere; sunken pits and stake rows are known from Yayoi moated villages such as Yoshinogari; sledges (*shura*) moved heavy loads; salt was boiled in pots on the coast.
- **Unproven:** alarm boards on ropes this early (bird-scaring clappers are known later). Bandages of boiled hemp.
- **Ours:** the lost street, the camps' names and customs, the fire trench, counting dues by door.
- These come from general knowledge and earlier search summaries, not from originals read for this page. Check before final art.
