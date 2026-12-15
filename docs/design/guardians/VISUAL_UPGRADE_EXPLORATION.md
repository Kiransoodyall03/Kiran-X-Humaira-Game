# Guardian visual upgrade: exploration

Owner: P (Kiran) · Reviewer: A (Humaira, once told) · Date: 2026-12-14 · Status: exploration, nothing decided

Kiran asked how to make the guardians look better, in five areas: better textures, more complex modelling, texture variations, weapon variations, and armour texture variants. Every part of this note was checked against the repo, [GUARDIAN_MODEL_SPEC.md](../../GUARDIAN_MODEL_SPEC.md), [guardian_production_BRIEF.md](guardian_production_BRIEF.md), [SHIELDBEARER_KIT.md](SHIELDBEARER_KIT.md), the Godot 4.7 source and documentation, and published Kofun archaeology. Three readers mapped the current state. Four research lanes proposed options, and an adversarial reviewer checked each lane. Nothing was built, downloaded or changed.

## The short answer
1. **Textures come first, and everything else waits on them.** Today the guardians have no texture maps at all: every surface is a flat `clay_<tag>` colour, and the kit's low meshes have no UVs to bake into. The rivets, dents, folds and rope twist modelled on the high-poly meshes don't reach the game yet. A bake step clears the PS3 bar more than any other change, and every variant idea below needs UVs and masks from it.
2. **Variants should mostly be wear and tint on shared textures, not new texture sets.** One armour set plus one shader driven by a per-guardian seed can make 8 guardians look like individuals for almost no extra memory.
3. **Weapon variants stay within capture gear.** The lore rule is "they must not kill her, because her death frees the cat" ([GUARDIANS_ROUND1.md](GUARDIANS_ROUND1.md) line 11, VISION pillar 2). So variety comes from shields, staffs and the hand mirror. Lethal Kofun weapons belong to another faction.
4. **More modelling is worth doing after the bake.** The piece caps Kiran confirmed today leave under 200 tris of headroom per piece, so any raise needs measured numbers first.

## 1. Textures (do first)
**Add `bake.py`,** run between `assemble.py` and `export_wip.py`. It does these steps:
- Unwraps every low mesh (Blender's SLIM minimum-stretch unwrap, packed into the spec's two shared 2048² sets: armour, and body+cloth).
- Puts procedural materials on the high-poly meshes, reusing the per-face `clay_<tag>` tags they already carry:
  - iron: blued, worn bright at edges and rivets, rust only in crevices;
  - bronze: polished on the high points, darker in the recesses;
  - lacquered leather; hemp; rope.
- Bakes high-poly to low-poly in Cycles (Selected to Active, with a cage): normal, AO, and albedo and roughness/metallic routed through Emit (a metallic BSDF bakes black diffuse).
- Packs ORM (occlusion, roughness, metallic) and wires it into the glTF Occlusion and Metallic/Roughness sockets, so Godot's importer builds a standard material that is then extracted to `MAT_guardian_<set>.tres`.
- Bakes props to their own 1024² maps and writes them back to `props.blend`.

**Memory and cost:** about 44–47 MiB of compressed textures (BC7/BC5 with mipmaps) in total, shared by all 8 guardians. It adds 0 tris. About 5–8 days of script work, mostly tuning seams and ray distances.

**For the painterly filter:** edge wear at least 8–12 mm wide, and albedo in large calm value blocks. Fine noise turns to mush under the Kuwahara pass.

**Skin:** keep the MPFB UVs. Add Godot's subsurface scattering (Forward+ only, which painterly already needs), a skin detail normal, low-poly AO, a transparent cornea, and three tint materials for A/B/C.

**Corrections from review:**
- Godot's detail layer has **no roughness channel and no normal-strength control**. Scan roughness has to be baked into the main ORM. The detail layer can carry a weave/grain normal only: white detail albedo at about 0.2–0.3 alpha, Multiply blend, and a mask in UV1. It dilutes the baked normal slightly.
- The spec's validator rule "fail on overlapping UVs in a baked set" ([GUARDIAN_MODEL_SPEC.md](../../GUARDIAN_MODEL_SPEC.md) line 118) blocks mirrored or stacked islands. It needs Kiran's edit to apply only inside the 0–1 tile.
- Godot 4 has no native UDIM support. Stay with the two shared sets. If the armour texel density check fails (the estimate is 3.3 Mpx of outer armour against about 2.9 Mpx usable), stack identical plates in UV space before adding a set.

**Gate A on 2026-12-21:** bake the armour set and props first, cloth next. If the bake isn't reading by about 2026-12-18, use a throwaway triplanar look-dev material (half a day, no bake) for the material check, or move the gate.

## 2. More complex modelling
**Ranked by visual gain per triangle:**

| Option | Gain | Cost | Status |
|---|---|---|---|
| **Measure first:** 8 shield-bearers at 4 m and 15 m on the RTX 3050. Frame time, draw calls including shadow passes, LOD on and off (pattern: `tests/perf/painterly_gpu_probe.gd`) | Sets the tri cap from numbers | ~1 day | Do first |
| **Plume and cord ends as alpha-hash cards** (core plus card fan instead of the `lens(15,8)` blob) | The crest is the top read and the tinted part; a ragged fibre outline is the biggest "not a toy" cue on the head | 1–2 days, ~0 tris, one 512² atlas | Fits the current caps; test with painterly on and off |
| **Extra culling on the body** (no subdivision) | Frees 1.5–3k tris for the head and hands | 1–2 days | Fits the current caps |
| **Stepped lames and thicker rims** on the cuirass, skirt, shoulder guards and neck guard | Biggest gain at 4 m and in the 30 m silhouette; a normal map can't change an outline | 2–4 days, +6–10k tris (SK → ~42–45k) | Needs Kiran to raise the cap, with probe numbers. Steps go inward so the hem and hurtbox don't grow |
| **Shoulder yoke and forearm guards** (Kofun cuirasses came with a yoke the shoulder guards hang from; haniwa warriors show arm guards) | Closes the bare gap between shoulder guard and hand; frames the face | 3–5 days, +3–3.5k tris | A look change: talk to Humaira first |

Correction from review: a Kofun "collar" piece is a shoulder yoke, not a collared cuirass. Don't name it "neck guard", because that already means the helmet's *shikoro*. Keep Japanese readings out of file names until they're checked against a catalogue.

## 3. Armour and texture variants
**The system:** one shared texture set, plus one packed mask baked alongside it, plus a `guardian_kit.gdshader`. The shader is made by converting a StandardMaterial3D, so it keeps everything the standard material does. Per-guardian values are set with `set_instance_shader_parameter` from a seed, with ranges in `data/guardians/guardian_variation.tres`. Code clamps them, so the palette can never drift toward black-and-white.

Each value is a shader uniform, set per guardian (Godot allows up to 16 per shader):

| Uniform | What changes |
|---|---|
| dye fade | blue-grey cloth from fresh to sun-faded |
| rope shade | undyed rope from pale to darker |
| crest and cord tint | the A/B/C tints already approved |
| edge wear | how bright the iron edges are worn |
| rust and grime | how much shows in crevices |
| bronze polish | from polished to dulled |

**Memory and cost:** about 3–11 MB more than one set. 0 tris, same draw calls. About 2–3 days once the bake exists.

**Before the bake:** per-surface tint copies of the current materials (half a day) can show the approved crest, cord and rope tints in the sandbox now. That work gets thrown away once the shader exists.

**Mesh variants:** crest types only. Shoulder guards stay, because they're part of the shield-bearer's issued look ([BRIEF](guardian_production_BRIEF.md), "Moving parts").

**Rejected by review:**
- Keikō lamellar for the binder contradicts the approved binder design (short tunic, laced leather vest). Keikō for officers needs a rank system nobody has asked for, plus a second 2048² set (+16 MB).
- Changing the number of shield bands breaks the shield's 30 m value key.

**Decisions this area needs:**
- A second custom shader breaks the spec rule "StandardMaterial3D everywhere, one mirror shader" ([GUARDIAN_MODEL_SPEC.md](../../GUARDIAN_MODEL_SPEC.md) line 42).
- Wear and fade uniforms count as "wear-level variants", which the brief puts out of scope for this pass.
- A rank system doesn't exist. If wanted, the cheapest Kofun-grounded marker is a matte gilt-bronze fitting zone. Gilt marks elite burials, and it must stay matte so the chest mirror remains the only glint. Humaira should be asked first.

## 4. Weapon and gear variants
Guardians carry capture gear only, so variety comes from these props:
- **Shield family:**
  - Outlines (a) and (b) for the shield-bearer; (c) for the binder or an officer.
  - Every variant keeps the sawtooth bands, which are its 30 m read.
  - Optional lacquered-leather surface: brown-black, never red. Bronze-inlay bands only, because rope bands on dark lacquer would be the banned black-and-white pairing.
  - Three shields fit one 2048² atlas at about 870 px/m; a 1024² map holds only one. That changes the props budget, so it's Kiran's call.
- **Staff family:** short staff, the binder's rope staff, and head-fitting variants. Bake them to unique UVs. A tiling trim sheet would need its own exception in the spec and the validator.
- **Hand mirror (month 2, mirror-priest):** small concentric or chokkomon backs at 128–256². A chokkomon mirror is attested from Shin'yama Kofun, Nara; check it against a catalogue before shipping. The chest mirror stays uniform: it's the faction badge, and its back is hidden.
- **Forked capture pole:** only as an invented tool, a rope-lashed forked branch, never a *sasumata*. Sasumata and similar capture tools are Muromachi/Edo, which would break the Kofun-only rule. Deferred until someone designs a pin or trip mechanic.
- **Lethal Kofun weapons** (ring-pommel *tachi*, socketed iron *hoko* spear, bows): historically right and striking, but giving them to guardians erases the faction's main idea. Use them for another faction, or rewrite the lore on purpose.

**Pipeline changes for prop variants:**
- `export_wip.py` asserts `len(props) == 3`, so that check must loop over variants instead.
- Add `@export var shield_scene / staff_scene: PackedScene` to `guardian_showcase.gd`.
- Don't use inherited `.tscn` files to swap props: an inherited scene can't replace an inherited child.

**Cost:** about 11 + 2.7 MB of textures; tris unchanged per guardian.

## Suggested order
1. **Now → Gate A (2026-12-21):** `bake.py` (UVs, normal/AO, procedural albedo/ORM) on the armour set and props, then skin SSS and tints. Write `validate_asset.py`'s texel and overlap checks to match.
2. **Alongside:** the 8-guardian performance probe, plume and cord cards, extra body culling.
3. **After Gate A:** the variant shader with tints first, then wear if the scope is reopened. Shield and staff variants. Crest variants.
4. **Needs a decision first:** cap raise and stepped lames; yoke and forearm guards; a rank system; the prop atlas budget.

## Open questions for Kiran
1. Accept a second custom shader (`guardian_kit.gdshader`) for per-guardian variation? (Changes GUARDIAN_MODEL_SPEC line 42.)
2. Bring wear and fade variation into this pass? (The brief currently rules it out.)
3. Should guardians have a visible rank (rank and file, leader)? If yes, ask Humaira before designing it.
4. Raise the SK cap from 25–40k to about 45k, once the probe numbers are in?
5. Change props from 1024² each to a shared 2048² shield atlas, for shield variants?
6. Edit the validator rule so mirrored or stacked UV islands are allowed inside the 0–1 tile?
7. Keep blades off guardians (recommended), and give lethal Kofun weapons to another faction?

## Not checked
- No Blender or Godot run. Bake times, SSS frame cost, auto-LOD on meshes with shape keys, and the 3.3 Mpx armour area are estimates.
- The Japanese readings for the yoke and shoulder-guard terms; chokkomon on Kofun shields; and bark-fibre versus paper streamers. All need a museum or catalogue check before they go into names or docs.
- The Rope001 zip's contents and licence. Any texture source outside the approved list needs Kiran's OK before downloading.
