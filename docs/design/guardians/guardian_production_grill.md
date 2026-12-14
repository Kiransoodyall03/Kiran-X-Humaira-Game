# Guardian production pass — grill capture

**Date:** 2026-12-07 · **Asked:** Kiran (P) · **Goal:** lock the specifics of the guardian production pass (shield-bearer first, then binder and mirror-priest) at "at minimum PS3-level realism", before any asset is built. Works from the approved plan (`C:\Users\humai\.claude\plans\let-us-start-getting-resilient-snowflake.md`) and [GUARDIANS_ROUND1.md](GUARDIANS_ROUND1.md). Nothing gets built until [guardian_production_BRIEF.md](guardian_production_BRIEF.md) (this folder) is confirmed.

## Summary / key decisions
1. **Bar:** Demon's Souls knights.
   - Judged side by side at 1.5 m and 4 m, painterly on and off.
   - "Real form, calm surface": PS3-level shapes, folds, normals and material response. Colour is procedural, in calm value blocks (ART_BIBLE recipe).
   - CC0 scans are used only for normal and roughness micro-detail.
2. **Shield-bearer look:**
   - Male MPFB body.
   - Blued iron with gilt-bronze trim.
   - Tall cedar plank shield: carved, soot-darkened triangle bands, bronze rim, rope lashing. No mirror on it; the chest mirror stays the only glint.
3. **Variants:** 3 (A, B, C). Faces are shape keys on one mesh; skin, crest and cord colours are tints. One armour texture set.
4. **Motion:**
   - Spring chains on the bell-skirt plates, cord ends and helmet neck guard; shoulder guards stay rigid.
   - UAL covers 7 of 9 clips. `look_around`, `alert` and the "grounded wall" left-arm shield pose are authored by script.
5. **Tech:** one custom shader (mirror glint). The bar is 60 fps at 1080p with 8 shield-bearers in view on the RTX 3050 Laptop.
6. **Files:** straight into `source_art/characters/guardian/` and `assets/characters/guardian/` on Kiran's say-so. The ownership request is skipped ("skip request"). OWNERS.md and CLAUDE.md get a note that Humaira hasn't been asked yet.
7. **Downloads approved:** MPFB 2.0.18, MakeHuman system assets, 8 CC0 scans. All kept out of git.
8. **Timeline:** start now; clay review; Gate A by Dec 21. Gate B, the binder (male) and the priest (female) go into the month-2 plan.
9. **Not this pass:** AI and behaviour, sound, VFX, shield break, helmet-off state, wear-level variants.

**Tally:** 14 questions · 12 took the recommendation · 2 chose another option (Q2 file homes, Q13 camp variety) · 0 free text.

## Settled before the grill (approved plan, not re-asked)
- Claude builds all guardian art by Blender script (Blender 5.2, `D:\Blender`, command line); Humaira reviews renders.
- Scope: assets + in-engine integration. Guardian AI/stealth behaviour is a separate plan.
- Order: shield-bearer first; binder and priest reuse its body, rig, kit and scripts.
- Bar: at least PS3-level realism, judged at 1.5 m (deathblow) and 4 m (default camera) in neutral look-dev light, with and without the painterly filter.
- Godot features first (StandardMaterial3D/ORM, detail maps, SSS, alpha hash, auto LODs, SpringBoneSimulator3D); one custom shader (mirror glint).

## Facts found before asking
- Godot 4.7.2 has these classes (ClassDB probe, 2026-12-07):
  - SpringBoneSimulator3D, with sphere, capsule and plane collisions
  - SoftBody3D
  - LookAtModifier3D and RetargetModifier3D
  - ORMMaterial3D, detail maps, SSS
- Round 1 already planned "one rig, three costumes, male and female body variants" on SkeletonProfileHumanoid, shared with the heroine.
- Month 1 ends Dec 21. Guardians are not in the month-1 plan, and the month-2 plan is due in week 4.
- Zone 01 has a guardian camp / stealth pocket with placeholder stealth volumes. Guardian count and time of day are not set.
- `.gitattributes`: `.blend` and `.glb` go to LFS and are lockable; PNG, JPG and EXR go to LFS.
- Download candidates (nothing downloaded yet):
  - **MPFB 2.0.18 add-on:** `add-on-mpfb-v2.0.18.zip`, 45,956,992 bytes (~46 MB), from extensions.blender.org. Code is GPL-3.0+; needs Blender 4.2 or later.
  - **MakeHuman assets:** `makehuman_system_assets_cc0.zip`, 280,737,770 bytes (~281 MB), from files.makehumancommunity.org. CC0.
  - **Quaternius animation libraries:** UAL 1 Standard (15 MB) and UAL 2 Standard (17 MB), from quaternius.itch.io. CC0.

## Q&A log
(one entry per answer: Asked / Captured / Recommended vs chosen / Flags)

### Q1 · Realism yardstick
- **Asked:** which game is the yardstick for "at least PS3-level realism"?
- **Captured:** **Demon's Souls / Dark Souls (FromSoftware PS3) knights.** The silhouette, armour, cloth and materials carry the realism; faces mostly hidden. Plan budgets stand: 25–40k tris and 2048² sets per role. The face must hold up at deathblow distance, but it is not the main load.
- **Recommended vs chosen:** took the recommendation.
- **Flags:** none.

### Q2 · Where the files live (request skipped)
- **Asked:** with the Humaira request skipped, do the guardian files go in P-owned staging folders or straight into her folders?
- **Captured:** **straight into her folders, on Kiran's say-so: "Use her folders, I'll tell her".**
  - Blender side goes in `source_art/characters/guardian/`; Godot side goes in `assets/characters/guardian/`.
  - At build time, add one line to `OWNERS.md` and to `CLAUDE.md`: guardian art is built by P by script, and Humaira hasn't been asked yet. Make no claim that she agreed.
  - This exception covers the guardian folders only. Every other A-owned path stays off limits.
- **Recommended vs chosen:** chose another option (I recommended P-owned staging plus a later `git mv`).
- **Flags:** Kiran tells Humaira (open flag). Risk: a clash if she starts guardian files or takes LFS locks there.

### Q3 · Downloads
- **Asked:** which downloads are approved?
- **Captured:** **all three approved.**
  - MPFB 2.0.18 add-on: `add-on-mpfb-v2.0.18.zip`, 46 MB, extensions.blender.org, sha256 `c075b3e9…2a2dad`.
  - MakeHuman assets: `makehuman_system_assets_cc0.zip`, 281 MB, files.makehumancommunity.org, CC0.
  - Scanned textures at 2K, about 126 MB, CC0:
    - from Poly Haven: `japanese_cedar_planks`, `hinoki_planks`, `rusty_metal_02`, `rust_coarse_01`, `brown_leather`, `rough_linen`, `hessian_230`;
    - from ambientCG: `Rope001`.
- **How they're handled:** each goes into its own empty folder and gets a hash check. All stay out of git; a fetch script (URLs + hashes) gets them again. The approval covers exactly these files; anything else gets asked first.
- **Already on disk:** UAL 1 + 2 glbs (incl. root-motion versions, the UAL female mannequin and a `ual_bonemap.tres`), in another session's scratchpad: `C:\Users\humai\AppData\Local\Temp\claude\s\907566888985\scratchpad\proj\ual_test\ual\`. Copy them somewhere durable before that scratchpad gets cleared.
- **Recommended vs chosen:** took the recommendation (all three).
- **Flags:** none.

### Q4 · Bodies under the costumes
- **Asked:** which bodies under the three costumes?
- **Captured:** **shield-bearer and binder are men; the mirror-priest is a woman** (grounded in the miko haniwa that carry mirrors).
  - Two MPFB bodies on one shared rig.
  - Each costume is fitted to exactly one body.
  - The shield-bearer uses the male body, built first.
- **Recommended vs chosen:** took the recommendation.
- **Flags:** none.

### Q5 · Armour finish
- **Asked:** what finish does the shield-bearer's armour get?
- **Captured:** **blued iron with gilt-bronze trim.**
  - Iron plates are dark, oiled/blued, with a cold blue-grey sheen.
  - Edges and rivets are worn bright; rust appears only in crevices.
  - Gilt-bronze rims on the helmet beak, the cuirass edges and the chest mirror.
  - Reads as an issued, cared-for uniform, on palette. The bake masks follow it: edge wear goes bright, crevices get rust and grime.
- **Recommended vs chosen:** took the recommendation.
- **Flags:** none.

### Q6 · Shield face
- **Asked:** what goes on the shield's face?
- **Captured:** **carved triangles with a bronze rim.**
  - Bands of sawtooth triangles from shield haniwa, cut into bare cedar and darkened with soot.
  - Bronze rim, and rope lashing at the plank joins.
  - No mirror on the shield: the chest mirror stays the only glint (the sightline cue). The light-dark bands must still separate at 30 m in fog.
- **Recommended vs chosen:** took the recommendation.
- **Flags:** none.

### Q7 · Shield break
- **Asked:** does the shield need a broken state in this pass?
- **Captured:** **not this pass.** One intact shield, built from separate cedar planks lashed with rope, so a later break follows the plank joins (a few extra meshes, not a rebuild). Whether and how it breaks is for the guardian AI plan.
- **Recommended vs chosen:** took the recommendation.
- **Flags:** none.

### Found mid-grill (not asked)
- **The earlier grill:** Humaira's grill (`docs/requests/character_model_process_grill.md`, 2026-11-27) set her pipeline:
  - T-pose;
  - sculpt, then manual retopo;
  - procedural Blender textures baked to image maps;
  - "semi realism", not "the overly realistic visual that normal blender textures give".
- **ART_BIBLE (A):** "Painterly realism comes mostly from lighting and environment art, not ultra-detailed characters"; "Semi-real procedural textures … reduced texture noise".
- **Conflict:** her art direction pulls against the PS3/Demon's Souls bar and the scanned textures. Asked as Q8.
- **UAL hands-on test** (`TOOLS_3D_EVAL.md`, 2026-12-06): 43 + 43 clips, CC0. 16/16 clips play after a SkeletonProfileHumanoid retarget. UAL2 has `Sword_Block` and hit-knockback. There are no parry, deathblow or side/back dodge clips.
- **Mixamo:** ART_SPEC allows Mixamo for prototyping only ("check the license before shipping").
- **Frame rate:** frames are counted at 60 fps (COMBAT_SPEC, ANIMATION_CLIPS). No frame-rate target for the game is written down. The test machine is an RTX 3050 Laptop.

### Q8 · Reconcile the PS3 bar with ART_BIBLE
- **Asked:** your bar (PS3, Demon's Souls, scans) and Humaira's art bible (semi-real, not ultra-detailed characters, reduced texture noise) pull different ways. Which way do we go?
- **Captured:** **real form, calm surface.**
  - PS3-level where it counts: anatomy, armour shapes, cloth folds, baked normals, and how each material catches light.
  - Colour (albedo) stays procedural in large, calm value blocks: her recipe.
  - Scans feed only normal and roughness micro-detail (grain, weave, pitting), never photo colour.
  - Test: meets the Demon's Souls yardstick at 1.5 m, sits beside her heroine without clashing, and doesn't smear under the painterly filter.
- **Recommended vs chosen:** took the recommendation.
- **Flags:** none. ART_BIBLE needs no change; this follows her recipe.

### Q9 · Moving parts (shield-bearer)
- **Asked:** which parts should swing, as SpringBoneSimulator3D chains?
- **Captured:** three chains, and everything else stays rigid with folds baked in:
  - **Bell skirt plates:** 6 plates, one bone each; stiff and angle-limited, with thigh capsules.
  - **Rope and cord ends:** cuirass ties, helmet chin cord, knee ties; light and loose.
  - **Helmet neck guard (shikoro):** a small, stiff sway.
  - **Shoulder guards: not picked.** They stay rigid on the upper-arm bones, which avoids clipping into the shield arm.
  - Each chain gets collision capsules and a smoke test that it settles without exploding.
- **Recommended vs chosen:** took the recommendation.
- **Flags:** none.

### Q10 · Performance bar
- **Asked:** what's the pass/fail performance number for Gate B?
- **Captured:** **60 fps at 1080p with 8 shield-bearers in view**, in Zone 01, on the RTX 3050 Laptop.
  - LODs, spring bones and the painterly filter all on.
  - At most 16.6 ms per frame, measured windowed like the painterly GPU probe.
- **Recommended vs chosen:** took the recommendation.
- **Flags:** none.

### Q11 · How the tall shield is held (and clip sources)
- **Asked:** how does the shield-bearer hold the 1.30 × 0.52 m shield, given that UAL's shield clips assume a medium shield at chest height?
- **Captured:** **a grounded wall.**
  - **Walking:** carried upright at his left side by the handle, bottom about 17 cm off the ground (the round-1 pose).
  - **Blocking:** planted in front, bottom edge near the ground, top at eye level, with him crouched slightly behind it.
  - **How:** a left-arm pose layered over every UAL clip, authored by script.
- **Clip sources:** UAL covers 7 of the 9 planned clips:

  | Planned clip | Source |
  |---|---|
  | idle | `Idle_Loop` |
  | walk | `Walk_Loop` or `Walk_Formal_Loop` |
  | run | `Jog_Fwd_Loop` |
  | shield block | `Idle_Shield_Loop` |
  | stagger | `Hit_Knockback`, `Idle_Shield_Break` |
  | knockout | `Death01` |
  | get_up | `LayToIdle` |
  | look_around | authored by script |
  | alert | authored by script |

  - Check that `Death01`'s end pose matches `LayToIdle`'s start pose; if not, author a short blend.
- **Recommended vs chosen:** took the recommendation.
- **Flags:** none.

### Q12 · Timeline
- **Asked:** when does this happen, relative to month 1 (ends Dec 21)?
- **Captured:** **start now, alongside the month-1 wrap-up.**
  1. Toolchain, body and armour kit first.
  2. **Clay review** of form only (no textures), added before Gate A.
  3. **Gate A** (textured renders at 1.5 m and 4 m) **by Dec 21**.
  4. Gate B (in engine, perf), the binder and the priest go into the month-2 plan (due in week 4).
- **Recommended vs chosen:** took the recommendation.
- **Flags:** none.

### Q13 · Anything not touched
- **Asked:** anything we haven't touched? The defaults offered were:
  - one look per role;
  - face built to 1.5 m, under the beak, no helmet-off state;
  - no sound, VFX or AI;
  - one custom shader;
  - Kiran signs off.
- **Captured:** **camp variety this pass.** Build variants of the shield-bearer now (face, skin tone, crest colour, wear) so a camp of eight doesn't read as clones. The other defaults stand.
- **Recommended vs chosen:** chose another option (I recommended "nothing, write the brief").
- **Flags:** the variant count and what varies must be concrete for Gate A. Asked in the brief check.

### Brief check · Variants
- **Asked:** how many shield-bearer variants, and what changes between them?
- **Captured:** **3 variants (A, B, C) sharing one armour texture set.**
  - Three faces as shape keys on one body mesh (MPFB face sliders baked into blend shapes).
  - Three skin tones, and three crest and cord tints from the palette (blue-grey, undyed rope, bronze), all as material tints.
  - A camp of eight mixes them.
  - Gate A adds a check of each face at 1.5 m and a lineup of all three at 4 m.
- **Recommended vs chosen:** took the recommendation.
- **Flags:** none.

### Sign-off and rating
- **Brief:** Kiran confirmed the read-back ("Yes, write the brief"). Written to [guardian_production_BRIEF.md](guardian_production_BRIEF.md).
- **Grill rating:** "Nailed it". Scorecard (numbers only): [261207_GRILL-REPORT_guardian-production.md](261207_GRILL-REPORT_guardian-production.md).

## Open flags
- **Tell Humaira** that P is building guardian art by script in `source_art/characters/guardian/` and `assets/characters/guardian/`. Who: Kiran. Why: these are her folders under OWNERS.md; she may have plans or locks there.
- **Reference shots:** 2–4 Demon's Souls knight screenshots (about 1.5 m and 4 m framing) into `docs/design/guardians/refs/`, for the side-by-side at the clay review and Gate A. Who: Kiran. Why: the realism bar is judged against them.
- **Month-2 plan:** Gate B, the binder and the priest need a slot in the month-2 plan (due in week 4). Who: Kiran.
- **Risk, not a person:** MPFB 2.0.18 lists Blender ≥ 4.2 with no upper limit, but nobody has run it on Blender 5.2 yet. If it fails there, fall back to a body modelled by script, or ask before downloading a Blender 4.x LTS.
