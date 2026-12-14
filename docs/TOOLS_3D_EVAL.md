# 3D / AI tool evaluation (from 4 Instagram reels)

Owner: P · Reviewer: A · Date: 2026-12-06 · Status: research plus tests in scratch projects; nothing added to the repo

The four reels Kiran saved, checked against the repos and docs on 2026-12-06 and judged against our constraints: Godot **4.7.2 official build** (pinned, Windows export), `ART_SPEC.md`, and `requests/character_model_BRIEF.md`, which rules **out** AI image-to-3D and auto-retopology for characters. All art output is A-owned (`source_art/`, `assets/**`), so anything below that makes art is Humaira's call.

## Verdict table

| Tool (reel) | Real? | Claim accurate? | Fit for us | Action |
|---|---|---|---|---|
| **Jolt Physics** (2) | Yes, MIT | Yes (used in Horizon Forbidden West, Death Stranding 2) | **Already in use**: `project.godot` has `3d/physics_engine="Jolt Physics"`; built into Godot since 4.4 | None |
| **Recast Navigation** (2) | Yes, Zlib | Yes | **Already in use**: Godot's navmesh baking is Recast 1.6.0 (Zone 01 navmeshes) | None |
| **meshoptimizer** (2, "faster models") | Yes, MIT | Yes | **Already in use**: Godot uses it for import LODs (`ART_SPEC` "Godot auto-generates LODs") | None |
| **Terrain3D** (2) | Yes, MIT, v1.1.0 (2026-10-30) | Yes | **Good candidate** for later outdoor zones (forests, mountains). GDExtension, works on official 4.5–4.8 builds, Windows OK | Spike when a zone needs real terrain; not Zone 01 (greybox is boxes on a 1 m grid) |
| **Effekseer for Godot 4** (2) | Yes, MIT, 1.80.5.1 patched for 4.7 | Yes | **Possible** for spell/corruption/hit VFX. Small community (123 stars); effects are made in a separate editor | Optional spike vs Godot's own GPUParticles3D; only if particles fall short |
| **Material Maker** (2, "textures") | Yes, MIT, 1.8 (built on Godot 4.7.2) | Yes | **Possible** for A: tiling/painterly textures exported as maps. Standalone app, no integration | Mention to Humaira as an option next to her Blender bake workflow |
| **Voxel Tools** (2) | Yes, MIT | Yes | **No.** Full version needs a custom engine build (breaks the 4.7.2 pin); destructible voxel worlds don't fit hand-built Sekiro-style zones | Skip |
| **FastNoise2, ozz-animation, The-Forge** (2) | Yes | Overstated | **No.** C/C++ libraries with no Godot plug-in (Godot already has FastNoiseLite and its own animation system); The-Forge is a separate engine | Skip |
| **Scenario for Blender / "Blender OS"** (1) | Partly. Real repo `scenario-labs/blender-plugin` (GPL, Blender 5.0+, "Experimental"); no product named "Blender OS" | Features exist, but every one is a **paid cloud call** (Scenario credits, $15–75/mo; free-plan output not for commercial use) | **No for characters** (brief bans AI-to-3D). Weak for environments: generated meshes still need retopo, UVs and baking to hit our budgets and painterly look | Skip; at most A could try its blockout/PBR tools on a free trial for mood exploration |
| **WASD Engine + MakeHuman** (3) | Yes. WASD = GPL AI-agent app wrapping an embedded "Godot 4" + Blender, 1 month old, paid tiers. MakeHuman/MPFB2 = real, core assets CC0 | Overstated: the "~30 animations" are **Quaternius UAL** (CC0), not MakeHuman, and the AI only runs a retarget script | WASD: **No** (second Godot runtime of unknown version; Claude Code already drives our Godot). MakeHuman: **placeholder bodies only** (realistic sliders, not our original heroine) | See "Worth taking" below |
| **Claude driving Blender** (4) | Technique is real; obsidiandiffusion's skill is not published | Renders yes; game-ready no without an explicit pipeline | **Useful for A's environment kit** if scripts enforce budget, UVs, bake, glb export | See "Blender MCP" below |

## Worth taking

1. **Quaternius Universal Animation Library 1 & 2** (CC0, free subsets, GLB, "compatible with Godot"). UAL2 has `Sword_Block`, sword combos, dash, hit-knockback. Retargeted through `SkeletonProfileHumanoid` they can replace the capsule placeholders in `ANIMATION_CLIPS.md` for blockout testing, as `ART_SPEC` already allows Mixamo for prototyping. CC0 is cleaner than Mixamo's terms. The clips would live under `assets/` (A-owned), so this is a request to Humaira, not something P adds.
2. **Terrain3D**, when a zone needs sculpted terrain. Verify with a sandbox spike: load, paint, navmesh bake, Windows export, smoke tests green.
3. **Material Maker**, as an optional texture tool for A.

## Blender MCP (Claude driving Blender)

- This machine is configured for **`mcp-for-blender`** (ahujasid, ~37.6k stars, GPL, Blender 3.0+, telemetry already disabled in the config). It timed out at session start. The usual causes: Blender not open with the add-on's server started (N-panel → Start), the add-on not enabled after a Blender upgrade (issue #431), or something else on port **9876**.
- Alternative: the **official Blender Lab MCP** (`projects.blender.org/lab/blender_mcp`, Blender 5.1+, minimal, no paid upsells). It also uses port 9876, so run only one.
- Security: all of these accept unauthenticated local connections and execute arbitrary Python in Blender. Only run them while you're using them.
- Fit: good for scripted **modular environment pieces** (1 m grid, `SM_` names, `-col` suffixes, 1–10k tris), scattering, and batch export/cleanup. The script has to apply transforms, check the triangle budget, UV at 512–1024 px/m, bake procedural materials to `T_*` maps, and export `.glb` per `ART_SPEC`. Procedural shaders and "every brick as geometry" don't survive glTF or our budgets.
- Community Blender skills exist (e.g. `EL4CTEO/blender-skills`, MIT, Blender 5.2+), but its star growth looks inflated. Read it before trusting it.

## Hands-on test (2026-12-06, scratch projects, official Godot 4.7.2, RTX 3050 Laptop)

| Tool | Rating | What was tested | Result |
|---|---|---|---|
| Quaternius UAL1/UAL2 (free Standard) | **4/5** as placeholder clips | 43 + 43 clips, CC0 confirmed. BoneMap → SkeletonProfileHumanoid (Overwrite Axis, Normalize Position Tracks) onto a stand-in rig with Mixamo-style names, Blender bone axes, 1.70 m | 16/16 clips play; limb directions within ~2° mean / 6.5° worst of UAL's own mannequin (fixed rest-pose offset). Blockers: our wrapper wiring (`heroine.tscn` AnimationTree root) can't resolve `%GeneralSkeleton` tracks (fixed: `HeroineAnimationDriver.bind_rig`); names need mapping to `A_heroine_*`; stretched swings land 3–6 frames off the active window. No parry, deathblow or side/back dodge clips |
| Terrain3D v1.1.0 | **4/5** for later outdoor zones | Load in official 4.7.2, sculpt + save + reload, raycast and character landing under Jolt, navmesh bake + path, Windows export, GPU time | All pass, incl. the exported exe. 256 m region = 248 KB `.res`. ~1.8 ms GPU at 1080p (default material). Gaps: our navmesh rebuild's parser doesn't see terrain (needs `generate_nav_mesh_source_geometry`); export adds a 3.9 MB DLL; the node mixes art and collision |
| Material Maker 1.8 | **2/5**, optional GUI tool for A | Batch export (`--export-material`) to Godot 4 targets; GUI launch | GUI launches. CLI export segfaults every time (open bug [#1506](https://github.com/RodZill4/material-maker/issues/1506)); no files written. GUI export not tested. Overlaps the Blender bake recipe in `ART_BIBLE.md` |

## Unverified

The exact Jolt/meshoptimizer versions in the 4.7.2 tag (checked Godot master), MPFB's exact Blender 5.x support, Mixamo's current terms, Scenario's per-job prices and third-party model licences, which Godot version WASD embeds, and the original source of reel 2's list (it appears to come from @heyrimsha on X, not Nick Saraev).
