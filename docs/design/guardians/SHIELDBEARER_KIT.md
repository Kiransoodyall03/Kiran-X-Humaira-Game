# Shield-bearer kit: construction notes

Owner: P (Kiran) · Reviewer: A (Humaira, once told) · Date: 2026-12-07 · Status: targets for the clay review

How each piece of the production shield-bearer is built. It turns the round-1 blockout ([GUARDIANS_ROUND1.md](GUARDIANS_ROUND1.md), `../heroine/kit/guardian.py` `G1`) into Kofun-period construction at the bar in [guardian_production_BRIEF.md](guardian_production_BRIEF.md). Budgets, names, bones and sockets follow [GUARDIAN_MODEL_SPEC.md](../../GUARDIAN_MODEL_SPEC.md). Numbers here are targets: a script may move them if the fit or the silhouette asks for it, and says so.

## Pieces
| Piece | Script | Low-poly budget | Rides on | Tags |
|---|---|---|---|---|
| Body (visible parts, eyes, brows, lashes, teeth) | `build_body.py` | 13k | skin weights | skin |
| Helmet: bowl, beak, neck guard, crest, chin cord | `build_helmet.py` | 4.5k | head; neck guard `neck_guard_*`; cord ends `cord_*` | iron, bronze, rope |
| Cuirass (*tankō*), straps, ties | `build_cuirass.py` | 6k with the guards (pooled) | chest/spine; tie ends `cord_*` | iron, bronze, leather, rope |
| Shoulder guards ×2 | `build_cuirass.py` | in the cuirass's 6k | upper arm L/R | iron, leather |
| Bell skirt, 6 plates (*kusazuri*) | `build_skirt.py` | 3k | `skirt_plate_*` | iron, bronze, leather |
| Garments: sleeves and collar, trousers, knee ties, leg wraps, shoes | `build_cloth.py` | 8.8k | skin weights; tie ends `cord_*` | cloth, cloth2, rope, leather |
| **SK total** | | **≈ 35k** (25–40k) | | |
| Chest mirror | `build_props.py` | 1.5k | `mirror_chest` | bronze |
| Shield | `build_props.py` | 3k | `shield_L` | wood, bronze, rope |
| Staff | `build_props.py` | 1k | `weapon_R` | wood, iron |

Caps confirmed (Kiran, 2026-12-14): body 13k, helmet 4.5k, cuirass and shoulder guards 6k pooled, skirt 3k, garments 8.8k. The first build measured body 12,987, helmet 4,300, cuirass and guards 5,884, skirt 2,924, garments 8,612; SK total 34,707.

## Rules for every piece
- Fit to the body's landmarks (`_cache/work/body_landmarks.json`, T-pose rest), never to the 1.70 m round-1 mannequin. Every piece must fit all three face variants.
- Clearances at rest: garment 3 mm or more off the skin; armour 6 mm or more off the garment; nothing penetrates in the T-pose.
- Iron: model plates 3 mm thick; lames overlap 8–12 mm; rivet heads 5 mm across at 25–35 mm spacing along bands. Gilt-bronze rims are U-section strips 5 mm wide.
- **High-poly** (bake source, clay-review renders): a bevel on every edge (1 mm or more), rivet heads, lame overlaps, lacing, slight hammer dents, cloth folds, seams and rope twist.
- **Low-poly** (game mesh): the silhouette of the high-poly with no facets visible at 1.5 m (24 or more segments around round forms such as the helmet bowl), weighted normals on hard edges, clean quads where it deforms.
- Symmetric, like issued armour. The only asymmetry is the cuirass opening on the wearer's right front.
- Object names `<piece>_<part>_high` / `<piece>_<part>_low`, using the `gkit/geo.py` conventions (tag, piece, bone and level properties; `high` and `low` collections).

## Helmet: *shōkakutsuki kabuto* (beaked helmet)
The Kofun iron helmet whose keel projects forward like a ship's prow.
- **Bowl:** fits the head's bounding box over all three variants plus 12–15 mm. The lower edge sits just above the brows at the front and drops to the base of the skull at the back. Leave the ears clear.
- **Beak (keel):** rises from a ridge along the crown and runs forward over the brow, projecting 10–12 cm past the forehead and turning up 15–20° at the tip. Round 1 learned that a short beak reads as a samurai bell or a sci-fi helmet: keep it long and upturned. Gilt-bronze rim along the keel edge. At 1.5 m the face stays readable below it: eyes in shadow, nose and mouth lit.
- **Plates:** a brow band and a mid band, riveted, with triangular infill plates between them (the same sawtooth layout as the cuirass and the shield).
- **Neck guard (*shikoro*):** 3 overlapping lames hanging from the bowl's edge at the sides and back, never the front. Keep it narrow: it flares at most 3 cm past the bowl, unlike a samurai bell. Split into left, back and right segments for the `neck_guard_{L,B,R}` chains (2 bones each).
- **Crest:** a bronze cup on the crown holding a plume of bound fibre, 16–20 cm tall. Fan-shaped from the side and about 2 cm thin from the front, tilted back about 10°. Round 1 made it taller. Its tint changes per variant.
- **Chin cord:** rope from the bowl's sides under the chin, knotted, with two loose ends 8–10 cm long (`cord_*` chains).

## Cuirass: *tankō* (short riveted cuirass)
Iron, from the armpits to the waist.
- **Shell:** follows the torso sections about 2.5 cm outside the garment and flares a little at the bottom edge. It opens vertically on the wearer's right front, closed by 2–3 tie cords. A subtle hinge line runs down the left side.
- **Structure:** a back plate at the nape (*oshitsuke-ita*), 3–4 horizontal bands (chest, mid, waist), and rows of triangular infill plates between the bands in a sawtooth layout. Rivets at the plate corners along each band, about 30 mm apart.
- **Edges:** gilt-bronze rim at the neck, armholes, bottom edge and front opening.
- **Straps:** two leather straps, 4 cm wide, over the shoulders from the back plate to the front.
- **Fit:** the armholes leave the shoulder joint free. Rigid on the chest/spine; nothing crosses the shoulder joint.

## Shoulder guards: *kata-yoroi*
- 5 curved iron lames, each 3.5–4 cm tall, overlapping downward like roof tiles, laced front and back with leather.
- They cover the top and outside of the upper arm, from just below the shoulder point to mid upper arm, and stay open on the inside.
- In the T-pose they lie along the horizontal upper arm. Rigid on the upper-arm bone; the top edge stays 2 cm below the cuirass armhole rim at rest.

## Bell skirt: *kusazuri*
- A flared bell from the waist (overlapping the cuirass bottom edge by 3 cm) to just above the knee. Hem flare about 0.27 m in x and 0.23 m in y, so the body stays inside 0.32 m. **Accepted (Kiran, 2026-12-14):** hem 0.297 m in x and 0.259 m in y, the cost of the hip-clearance and profile rules together; the hurtbox stays at 0.309 m and the back plate swings 14.5° of its 15° in the stride.
- **Profile (Kiran, 2026-12-12):** like a haniwa skirt, a trumpet: a short, soft turn out under the cuirass rim (35–45°), then a straight to slightly concave cone down to the hem, flaring at least 7° (aim for 8–12°) past vertical below z 0.85. Never a convex domed shoulder: the clay review read that as a drum, barrel or beehive. The slope stays monotonic from top to hem.
- **Six plates:** three at the front so the legs can stride (`F` centre, `FL` and `FR` at about ±40°), `L` and `R` at the sides (about ±95°), and one wide `B` across the back. Neighbouring plates overlap about 2 cm.
- **Each plate:** 3 horizontal iron lames riveted together (rigid), a gilt-bronze trim strip on the bottom edge, and leather lacing at the top edge onto the waist cord. The plate pivots at its top edge (its bone's head).
- **Clearance (Kiran, 2026-12-12):** at hip level (z 0.80–0.95) the bell's inside stays 4 cm or more off the trousers, which is about 50–55 mm off the skin (it was 70 mm off the skin, which forced the drum shape). A walking stride must still fit (thigh capsules in engine).

## Garments
- **Upper garment (*kinu*):** narrow tube sleeves to the wrist, slightly bunched at the cuff, and a crossed collar visible above the cuirass. The torso under the cuirass can be left out apart from a margin.
- **Trousers (*hakama*):** loose, gathered and tied just below the knee with rope (*ashi-yui*), billowing above the tie. The waist is hidden under the skirt.
  - **Billow (Kiran, 2026-12-12):** between z 0.45 and 0.56 the trousers puff out 60–70 mm off the skin and pinch back to 3–8 mm at the tie, so a visible bulge hangs below the skirt hem. From the side at 4 m at least 6 cm of trouser shows below the hem, and its widest point sits at least 25 mm outside the tie. This puffed-and-tied leg is a key haniwa cue.
- **Leg wraps:** cloth2 bands spiralling from below the knee tie to the ankle.
- **Shoes:** soft leather *kutsu* with a sole.
- **Folds:** drape with Blender cloth sim (pinned at the waist, shoulders and ties), then add seams and hems on the high-poly. The low-poly is clean quads for skinning.

## Props
- **Shield:** 1.30 m tall, 0.52 m wide, 3.5 cm thick.
  - 4 vertical cedar planks about 13 cm wide, lashed with rope at the joins (crossed pairs at 4–5 heights).
  - 3 bands of carved sawtooth triangles (top, middle, bottom; 10–14 cm tall; triangles 6–8 cm at the base, cut 4–5 mm deep; soot-dark in the texture), so the light and dark bands still separate at 30 m in fog.
  - Bronze U-rim around the edge, about 1.5 cm showing.
  - Back: two horizontal battens and a rope-wrapped handle at the centre of mass (`shield_L`). No mirror on the shield.
- **Staff:** 1.50 m, 32 mm across with a slight taper, an iron ferrule at the foot, a bronze cap at the top, and a rope grip at hand height (`weapon_R`).
- **Chest mirror:** bronze disc 11 cm across with a 5 mm rim and a slightly convex polished face. The back has concentric relief bands and a central knob with a cord loop. Worn at mid chest facing forward, tied to the cuirass (`mirror_chest`). It is the only glint on the guardian.

## Open minors from the clay review (2026-12-14)
The rebuild passed all three review lenses. These minors are still open:
- **Helmet:**
  - in a low 3/4 view, the underside of the beak reads like a cap brim;
  - the plume is 62 mm thick;
  - a keel tab sits at the crest cup;
  - unverified: whether the custom normals survive into Godot.
- **Shoulder guards:** stepped front cut; lacing only at the top.
- **Skirt:** a kink where the plates overlap; no dents on the high-poly.
- **Garments:**
  - knee cuff 11–14 mm thick (limit 8);
  - pits at the elbows;
  - the collar reads as a plain V;
  - the leg wraps and shoes are plain;
  - the billow is uneven around the leg.
- **Cloth pose test (rig step):** fails with 1.2 mm at the armpit and 4 folded hakama faces. `build_cloth.py` exits 1 because of it.
