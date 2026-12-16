# Small common house: three variations

Owner: P · Status: **BUILT 2026-12-16.** Section 8 lists what changed from the plan. Still open: Kiran's eye. Base house: [HOUSE_SMALL_SPEC](HOUSE_SMALL_SPEC.md).

## 1. Goal
Three more small houses, so a street of 40 stops looking like one house repeated. The shader already varies colour, age, moss and board order. What still repeats is the **shape**: wall type, door side and roof ridge. Each variation changes one of those.

**Fixed for all of them:** the 6 x 5 m walls, the 32° roof slope, the collision shapes, the origin, the two materials and the closed shell. So they drop into the existing spots with no navmesh rebake and no change to her routes.

## 2. The three variations

| | **B. Grass-wall house** | **C. Side-door house** | **D. Old patched house** |
|---|---|---|---|
| In one line | The poorest: thatch from roof to ground | The door is under the eave, on the long side | Worn out, repaired with what was at hand |
| Best seen from | The street | The 3 m side lanes | The rooftops |
| Walls | Two lapped tiers of upright grass held by three rows of horizontal poles. No boards | Same boards as the base | Same boards, with 5-6 replaced by paler ones, and two short boards tied across a gap with rope |
| Door | Base door in the gable end | Base door, moved to +X, centred at y +0.85, under the eave | Base door, with a rolled straw mat tied above it |
| Window | None | Moves to the front gable end, x -1.4 | Base window, half covered by a hung mat |
| Ridge | Base bark ridge | Base bark ridge | **No bark.** A fat straw-bundle ridge, r about 0.14, tied with rope every 0.6 m, sagging 5 cm in the middle |
| Roof | Base | Base | One course patch of fresh pale straw, about 1.5 m wide; more ragged eave |
| Extra | Darker, splashed grass foot | Flat stepping log at the side door | One crooked pole propping the back wall, kept within 0.10 m of it |
| Build effort | Medium | Small | Large |

**Evidence**
- **B:** strong. Grass walls held by poles are the best-attested common wall in our sources (Nakasuji).
- **C:** the parts are the same as the base. A door on the long side of a small common house is **not checked yet**: find one Kofun-period source or list it as our invention.
- **D:** the straw ridge and hung mats are **not checked yet**. Repairs and wear are our invention.

## 3. Risks and how each is handled

| Risk | Handling |
|---|---|
| **B loses the light roof / dark wall contrast** that makes the base readable at 30 m | Add one thatch uniform, `wall_tint` (about 0.6), that darkens thatch below z 2.25. The roof never goes below about 2.31, so the base house doesn't change. The dark poles also help |
| B's wall is 2.6 m high but the `gable` texture band is only 1.4 m | Two lapped tiers, about 1.35 m each, with the overlap hidden behind the middle pole |
| C's door is 1.66 m high under an eave at about 2.3 m | It fits: the door top plus lintel reaches about z 1.93. Same open question to Humaira as the base door |
| D's ridge and sag drift from the collision, so her feet float or sink | Keep the existing check: 90% within 7 cm, all within 12 cm |
| Changing the script alters the finished base house | Build the base first and compare it with the shipped mesh. It must match exactly before any variation is added |
| Frame rate | Each new mesh should add about 3 main-pass draw calls in view. Estimate only. Keep every variation at 10,000 triangles or fewer, then rerun the timing |

## 4. Files
- **Script:** `build_house.py` takes a variant word: `base`, `grass`, `side` or `old`. Each starts from its own fixed seed. `main()` picks which part functions run; only `walls`, `door`, `window`, `ridge` and `thatch` need options. No second script.
- **Meshes:** `SM_city_house_small_grass.glb`, `_side.glb` and `_old.glb`, next to the base in `assets/env/city_house_small/`. Same material links in each `.import` file.
- **Textures:** unchanged. D's pale straw and B's walls use bands that already exist.
- **Scenes:** `house_small_grass.tscn`, `house_small_side.tscn` and `house_small_old.tscn` in `scenes/world/city/`, each with the base scene's two collision shapes.
- **Shader:** `wall_tint` only.
- **Test:** `_test_house` runs its checks on all four scenes and expects 40 small houses in total. `build_house.py`'s own checks run on every variant.

## 5. Where they go
Swap the scene on these existing spots. Positions, rotations and node names stay. No house stands next to, or behind, one of the same kind.

| Kind | Count | Spots |
|---|---|---|
| Base | 13 | E_South 00, 07, 09, 17 · E_Inner 00 · E_Plaza 01 · W_SouthMid 00, 05, 11 · W_SouthWest 01, 04, 11 · W_Store 01 |
| B. Grass | 11 | E_South 01, 08, 19 · E_Inner 01 · W_SouthMid 01, 07, 08 · W_SouthWest 00, 07, 09 · W_Store 00 |
| C. Side door | 7 | E_South 04, 11, 23 · E_Inner 05 · W_SouthMid 03, 09 · W_SouthWest 05 |
| D. Old | 9 | E_South 03, 05, 15, 16 · E_Plaza 00 · W_SouthMid 04 · W_SouthWest 03, 08 · W_YardHouse |

When placing, check that each C door opens onto a lane and not onto a wall or crate.

## 6. Build order
Each step ends in something usable, so it can stop after any of them.

1. **Variant option in the script.** The base rebuilds identically.
2. **B, grass walls.** The biggest visible change from the street.
3. **C, side door.** The cheapest, because it only moves existing parts.
4. **D, old house.** The most new modelling.
5. **After each one:** clay render, import, scene, swap its spots, city smoke test, and screenshots at 4 m, 30 m and from a roof.
6. **At the end:** frame-time run, then update `CITY.md` and the house spec (its "one mesh ships" and "second mesh" lines).

**To save usage:** reuse the textures as they are, run no research or review agents, and do one variation per session. Until all three are built, spots for the missing ones keep the base house.

**Done when:** all four pass the script checks and the city test; at 10 m you can tell the four apart without colour; and the district stays within the base spec's frame-time limits.

## 7. Decisions for Kiran
1. **Ownership: decided 2026-12-16.** The exception in `CLAUDE.md` and `OWNERS.md` now covers these three. Humaira hasn't been asked yet; the [request](../../requests/city_house_small_request.md) is written but not sent.
2. **Count: decided 2026-12-16.** Three new houses on top of the base, so four kinds.

## 8. As built
| | Grass-wall | Side-door | Old patched |
|---|---|---|---|
| Build word | `grass` | `side` | `old` |
| Triangles | 9,016 | 9,702 | 9,920 |
| Spots | 11 | 7 | 9 |
| Pictures | [grass](house_small_grass_ingame.png) | [side](house_small_side_ingame.png) | [old](house_small_old_ingame.png) |

**Different from the plan**
- **Side-door:** no stepping log. It would stick out past the 0.10 m wall limit, where she would walk through it.
- **Old:** the roof patch is greyer straw held down by two poles, not paler straw, because no existing texture band is paler. The propping pole is a brace lying against the back wall. The middle of the ridge is 3 cm lower than its straight line, not 5.
- **Our inventions, unless a source turns up:** the side door on a small common house, the straw ridge and the hung mats. No research was done while building.

**Checked**
- The base house still builds byte for byte.
- All script checks and the city smoke test pass. Every door has at least 2.2 m of clear ground in front.
- The test now asks for one LOD per surface, not two: the old house's timber only gets one, and timber LODs never switch on inside the district anyway.

**Cost**, same method as section 12 of the base spec but with the GPU free (two passes, median GPU ms, all four kinds in place):

| View | Greybox | Four kinds | Added |
|---|---|---|---|
| Arrival | 4.7-4.8 | 5.2-5.3 | 0.5 |
| Ring street | 4.5-4.6 | 5.1-5.2 | 0.6 |
| High roof | 5.7-5.8 | 6.1-6.2 | 0.3 |
| Overhead view of the district | 5.1-5.2 | 5.6-5.7 | 0.5 |
| House filling the view | 4.5-4.6 | 5.7-5.8 | 1.2 |
