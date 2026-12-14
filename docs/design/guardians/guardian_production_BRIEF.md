# Guardian production pass — brief

Confirmed by Kiran, 2026-12-07. This is the work order for building the guardians to production quality: start here, not from the chat.

Related documents:
- Capture of the grill: [guardian_production_grill.md](guardian_production_grill.md)
- Design: [GUARDIANS_ROUND1.md](GUARDIANS_ROUND1.md)

## Output
A production **shield-bearer** guardian in **3 variants**, built by Blender script and running in Godot 4.7.2. It covers:
- model, textures, rig and clips;
- spring-bone cloth;
- the mirror shader;
- the actor scene and the look-dev scene;
- a smoke test.

Later (month 2), the **binder** (male) and the **mirror-priest** (female) reuse the body, rig, kit and scripts.

## Who it's for
- **Players:** these are enemies for Zone 01's guardian camp.
- **Kiran** signs off every checkpoint.
- **Humaira** reviews once Kiran has told her about this work.

## Scope
**In:**
1. **Toolchain:**
   - MPFB 2.0.18 in Blender 5.2, run from the command line (`D:\Blender`);
   - MakeHuman system assets, CC0 scans, and the UAL clips (already on disk);
   - a fetch script;
   - `validate_asset.py`.
2. **Shield-bearer asset:** body, armour kit, cloth, textures, rig and skin, clips, 3 variants, exports.
3. **In engine:**
   - import and `MAT_guardian_*.tres` materials;
   - `shaders/guardian_mirror.gdshader`;
   - `scenes/actors/guardian_shieldbearer.tscn`, with SpringBoneSimulator3D chains;
   - `scenes/levels/sandbox/guardian_lookdev.tscn`;
   - an idle and walk showcase in the sandbox, plus one static guardian in the Zone 01 camp (AI off);
   - `tests/smoke/guardian_smoke_test.gd`, with its command added to the Testing section of CLAUDE.md.

**Not in this pass:** AI, behaviour or stealth logic · sound · VFX · shield break · helmet-off state · wear-level variants · any heroine change.

## Decisions and why
| Area | Decision | Why |
|---|---|---|
| Realism bar | Demon's Souls / Dark Souls (FromSoftware PS3) knights | Helmeted and armoured, so realism comes from form and materials. This is where a scripted build is strongest. |
| Look | **Real form, calm surface.**<br>• PS3-level anatomy, armour shapes, cloth folds, baked normals and material response.<br>• Colour is procedural, in large calm value blocks.<br>• Scans feed normal and roughness micro-detail only, never photo colour. | Meets the PS3 bar and Humaira's ART_BIBLE ("semi-real procedural textures … reduced texture noise") at the same time, and survives the painterly filter. |
| Bodies | Shield-bearer and binder male; priest female. Two MPFB bodies on one rig; each costume fitted to one body. | Kofun haniwa: warriors are men, and the shaman figures carrying mirrors are women. |
| Armour | Dark oiled/blued iron with a blue-grey sheen, worn bright at edges and rivets, rust only in crevices. Gilt-bronze rims on the helmet beak, cuirass edges and chest mirror. | On palette; reads as an issued, cared-for uniform. |
| Shield | 1.30 × 0.52 m, cedar planks lashed with rope, bands of carved, soot-darkened sawtooth triangles, bronze rim. **No mirror on it.** | It's the silhouette key. The chest mirror stays the only glint, which is the cue for where the guardian is looking. |
| Shield break | Not this pass. Because it's made of lashed planks, a break can be added later along the plank joins. | The guardian AI plan decides break rules. |
| Variants | **3 (A, B, C)**: faces as shape keys on one body mesh, plus skin, crest and cord tints from the palette. One shared armour texture set. | A camp of 8 doesn't read as clones, at low cost. |
| Moving parts | SpringBoneSimulator3D chains:<br>• 6 bell-skirt plates (stiff, angle-limited, thigh capsules);<br>• cord ends: cuirass ties, chin cord, knee ties (loose);<br>• helmet neck guard (stiff).<br>Shoulder guards stay rigid on the upper-arm bones. | Gives the motion read without the shoulder guards clipping into the shield arm. |
| Shield hold | **Grounded wall.**<br>• Walking: upright at his left side, held by the handle, bottom about 17 cm off the ground.<br>• Blocking: planted in front, bottom near the ground, top at eye level, with him slightly crouched behind it.<br>• Built as a left-arm pose layered over every clip. | He blocks from the front, so she has to go round. UAL's shield clips assume a medium shield at chest height. |
| Clips | From UAL:<br>• `Idle_Loop`, `Walk_Loop` (or `Walk_Formal_Loop`), `Jog_Fwd_Loop`<br>• `Idle_Shield_Loop` (block)<br>• `Hit_Knockback` and `Idle_Shield_Break` (stagger)<br>• `Death01` (knockout), `LayToIdle` (get up)<br>Authored by script: `look_around`, `alert`. | UAL covers 7 of 9. Check that `Death01`'s end pose matches `LayToIdle`'s start; if not, author a short blend. |
| Shaders | One custom shader: `guardian_mirror.gdshader` (bronze PBR with a view-dependent glint and a `glint` uniform from 0 to 1). Everything else uses StandardMaterial3D: ORM, detail maps, SSS on skin, alpha hash on hair cards, rim. | Use Godot's built-in features first; the AI will drive `glint` later. |
| Performance | 60 fps at 1080p with 8 shield-bearers in view, in Zone 01, on the RTX 3050 Laptop, with LODs, spring bones and painterly on. | Combat is counted in 60 fps frames. |
| Files | Blender side: `source_art/characters/guardian/`. Godot side: `assets/characters/guardian/`. Kiran's say-so ("Use her folders, I'll tell her"); the ownership request was skipped ("skip request"). | Cleanest final layout. |
| Timeline | Start now → clay review → **Gate A by 2026-12-21**. Gate B, the binder and the priest go into the month-2 plan. | Runs alongside the month-1 wrap-up. |

## Specs
- **Metrics (ART_SPEC):**
  - 1 unit = 1 m, +Y up, faces +Z, origin at the feet, transforms applied.
  - Height 1.70–1.78 m.
  - Body within 0.32 m of centre; carried props (shield, staff, mirror) don't count.
- **Budgets:**
  - Body plus costume: 25–40k tris.
  - Shield, staff and mirror: ≤ 3k tris each.
  - LODs are generated on import.
  - Texture sets: body and cloth 2048², armour 2048², props 1024², tiling detail maps 512².
  - Texel density: about 1024 px/m on armour and face, at least 512 px/m elsewhere.
- **Textures:** albedo comes from procedural Blender nodes baked to maps. Normal and AO are baked from the high-poly. Scans go into normal and roughness only (and into Godot detail maps).
- **Skeleton:**
  - Mappable to SkeletonProfileHumanoid, plus a `Root` bone.
  - Extra chains (2–3 bones each): `skirt_plate_{F,B,L,R,FL,FR}`, `cord_*`, `neck_guard_*`.
  - Sockets: `weapon_R` (staff), `shield_L`, `mirror_chest`, `fx_chest`.
- **Skinning:**
  - Each rigid armour piece is parented to a single bone: cuirass to chest/spine, plates to skirt bones, helmet to head.
  - Nothing rigid crosses the shoulder joint.
  - Cloth uses automatic weights plus cleanup, checked in the deformation test poses.
- **Names:**
  - Meshes: `SK_guardian_shieldbearer.glb`, `SM_guardian_shield.glb`, `SM_guardian_staff.glb`, `SM_guardian_mirror.glb`.
  - Clips: `A_guardian_<set>.glb`.
  - Textures and materials: `T_guardian_<part>_<map>`, `MAT_guardian_*.tres`.
- **Palette:** blue-grey, iron, bronze, undyed rope and hemp. No madder red (the heroine's colour), no black-and-white.

## First steps
1. Add a line to `docs/OWNERS.md` and to `CLAUDE.md`'s Ownership section: guardian art in `source_art/characters/guardian/**` and `assets/characters/guardian/**` is built by P by script; Humaira hasn't been asked yet.
   - Never write that she agreed.
   - Every other A-owned path stays off limits.
2. Write `docs/GUARDIAN_MODEL_SPEC.md` from this brief's Specs, with licences recorded per asset.
3. Downloads, then the toolchain, then the body and kit up to the clay review.

## Downloads (approved 2026-12-07; exactly these, anything else gets asked first)
| Item | File | Size | Source | Licence |
|---|---|---|---|---|
| MPFB 2.0.18 | `add-on-mpfb-v2.0.18.zip` | 45,956,992 B | extensions.blender.org, sha256 `c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad` | Add-on code GPL-3.0+ (never ships); generated meshes CC0 |
| MakeHuman system assets | `makehuman_system_assets_cc0.zip` | 280,737,770 B | files.makehumancommunity.org/asset_packs/makehuman_system_assets/ | CC0 |
| Scans, 2K | Poly Haven: `japanese_cedar_planks`, `hinoki_planks`, `rusty_metal_02`, `rust_coarse_01`, `brown_leather`, `rough_linen`, `hessian_230` (normal, ARM and displacement; skip colour). ambientCG: `Rope001` 2K-JPG. | ≤ about 126 MB | polyhaven.com, ambientcg.com | CC0 |
| UAL 1 + 2 | Copied into `source_art/characters/guardian/_cache/ual/` (with the UAL mannequin and `ual_bonemap.tres`) from the earlier test | — | quaternius.itch.io | CC0 |

Handling rules:
- Each download goes into its own new, empty folder and gets a hash check.
- Everything stays out of git, in a gitignored `source_art/characters/guardian/_cache/`.
- `source_art/characters/guardian/scripts/fetch_assets.py` gets them again; it records URLs and hashes in `downloads.lock.json` next to it (fetched and checked 2026-12-07, 30 files).

## Checkpoints and how it's verified
1. **Clay review (no textures):**
   - Turnaround front/¾/side/back on a 1.70 m grid.
   - Cycles clay close-ups at 1.5 m and 4 m, next to Kiran's Demon's Souls reference shots.
   - Silhouette, 155 px and 30 m fog re-tests (the round-1 render functions).
   - Hurtbox check: body ≤ 0.32 m from centre.
   - Kiran approves the form before any texturing.
2. **Gate A, by 2026-12-21:**
   - Textured Cycles renders at 1.5 m and 4 m in neutral look-dev light, side by side with the reference shots. Every row of this PS3 rubric must pass:

     | Area | PS3-level target |
     |---|---|
     | Form | Correct anatomy and proportions; no faceting on the silhouette at 1.5 m |
     | Surface detail | Sculpted folds, seams, stitching, dents, rivets, leather grain, pores, all as baked normal + AO |
     | Materials | Every material reads distinctly under one light: iron, bronze, lacquered leather, hemp, rope, wood, skin |
     | Fine detail up close | Fabric weave and skin micro-detail at deathblow distance |
     | Skin and eyes | Soft skin, wet eyes |
     | Hair | Not a solid lump |
     | Textures | 2048² per main set, 1024² props |
   - Each variant's face at 1.5 m, and an A/B/C lineup at 4 m.
   - Fog read; `validate_asset.py` exits 0.
   - Kiran signs off. If a face fails, the fallback is Humaira sculpting faces only (once she's told).
3. **Gate B (month 2):**
   - In-engine look-dev screenshots at 1.5 m, 4 m and lock-on distance, painterly on and off; Zone 01 fog read.
   - **Perf:** 8 shield-bearers in view, windowed, RTX 3050 Laptop, average frame time ≤ 16.6 ms over a 10 s capture.
   - **`guardian_smoke_test.gd` exits 0.** It checks that:
     - the scene loads with zero errors;
     - height is 1.70–1.78 m;
     - tris are within budget;
     - the bones, sockets and `Root` exist;
     - every clip track resolves;
     - springs settle within 300 frames without exploding;
     - the `glint` uniform exists;
     - the sandbox and Zone01 stay error-free.
   - The existing smoke tests, the gdUnit suite and the Windows build all still pass.
   - Kiran signs off.

## Never guess
- **The palette:** no madder red, no black-and-white.
- **Names:** no Bleach terms (CLAUDE.md, `docs/NAMING.md`).
- **Licences:** checked and recorded for every asset.
- **Humaira's agreement:** never written down as given.
- **Downloads:** nothing beyond the list above without asking.
- **A-owned paths:** off limits apart from the two guardian folders.
- **Engine version:** `config/features` in `project.godot` stays pinned.

## Open flags (Kiran)
- Tell Humaira about the guardian art in her folders.
- Put 2–4 Demon's Souls reference shots (about 1.5 m and 4 m framing) in `docs/design/guardians/refs/` before the clay review.
- Give Gate B, the binder and the priest a slot in the month-2 plan (due in week 4).
- Risk: nobody has run MPFB on Blender 5.2 yet. Fallbacks: a body modelled by script, or ask before downloading a Blender 4.x LTS.
