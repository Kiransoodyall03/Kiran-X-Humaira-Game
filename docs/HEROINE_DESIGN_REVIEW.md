# Heroine design review (before thumbnails)

Owner: P (Kiran) · Reviewer: A (Humaira) · Date: 2026-12-06 · Status: DRAFT for the week-2 design session

A critical pass over the heroine **before** any drawing starts. It checks the concept, the docs and the model pipeline against what the game actually does with her: camera, collision, combat data, painterly filter, animation list. Every number below comes from the repo, not from taste. The look itself is A's call (`ART_BIBLE.md`). This doc lists the constraints and risks, and proposes directions for her to thumbnail.

---

## 1. How the player actually sees her

Defaults: camera **4.0 m** behind, vertical FOV **70°** (`third_person_camera_config.gd`); Kuwahara radius 2 on top (`data/rendering/painterly.tres`).

| View | Visible height at her distance | Her height on a 1080p screen | Head (≈1/7.5) |
|---|---|---|---|
| Exploring, 4.0 m | 5.6 m | **~330 px** | ~44 px |
| Locked on to an 8 m monster (+4.4 m pull-back → 8.4 m) | 11.8 m | **~155 px** | ~21 px |
| Guardian's view across a stealth zone, 30 m in fog | — | silhouette only | — |

What follows from this:
- **She is seen from behind ~90% of play.** The back and the ¾-rear view carry her identity, not the face. Design the back first.
- **Face detail is invisible in play.** At 21–44 px, smeared by a 5×5 Kuwahara window, eyes, mouth and pores are gone. Only hair shape, the head-to-shoulder silhouette and one colour block read. The face matters only in the deathblow (50 f, close) and any future cutscene.
- **Fine detail dies in the filter.** Kuwahara turns high-frequency noise (fabric weave, pores, procedural grunge) into blotches. What survives: large value blocks, hard silhouette edges, 2–3 strong colours. Design in **value groups**, not texture.

## 2. Hard gameplay constraints on the design

| Constraint | Source | Design consequence |
|---|---|---|
| Body capsule r 0.35 m, h 1.70 m; hurtbox r 0.40 m | `scenes/actors/heroine.tscn` | Keep mass below the shoulders within ~0.45 m of her centre. Wide sleeves, flared hakama or a big cape stick out past the hurtbox: an enemy blade visibly passes through cloth and "misses", or clips walls and the camera. |
| Greatsword reach 2.6–2.8 m (hit box measured from where she stands in the active frames, after the lunge) | `data/attacks/greatsword_*.tres`, `player_combat.gd` | At full extension a 1.50 m blade tips out at ~2.3 m (measured in `design/heroine/ROUND1.md`). Blade **1.50–1.60 m**, total sword ~1.85 m. Shorter looks like it hits air. |
| Katana reach 1.8 / 1.8 / 2.0 m (was 2.2–2.4, lowered 2026-12-06) | `data/attacks/katana_*.tres` | A 0.80 m blade tips out at ~1.6 m; the enemy hurtbox covers the rest. Blade **~0.80 m**. |
| Greatsword 18–26 f startups, katana 8–12 f | `COMBAT_SPEC.md` attack table | The greatsword must read *heavy* in her body (wide stance, back and shoulder strength). The katana must read *light*. The body has to sell both. |
| Every clip in `ANIMATION_CLIPS.md` | animation list | Deformation test poses (section 6) come from this list, not generic poses. |
| Collision with the camera spring | `third_person_camera.gd` | Tall head-gear, horns or a sword hilt above the head poke into the camera when it is pushed in against walls. Keep the top of the silhouette at ≤ ~1.85 m. |

## 3. Problems with the concept as written

### 3.1 🔴 The Bleach risk is in the core concept, so the design has to work against it
`CLAUDE.md` and `VISION.md` ban Bleach character designs. The concept already has: a soul sword with a spirit inside that talks, an **oversized greatsword that switches to a katana form**, a spirit world, a cat that becomes tied to **captains**. Each one alone is fine. Together they push any default "anime swordswoman" toward the Bleach look. The visual design is where we pull away. **Never:**
- A black kimono-and-hakama uniform, or a white sleeveless overcoat.
- A guardless cleaver blade, a cloth- or bandage-wrapped tang, a chain or cord dangling from the pommel.
- Spiky orange hair; dark skin with purple hair and gold eyes on a woman tied to a cat.
- For the cat (later): a black cat with gold eyes, or a cat spirit that appears as a woman.

**Proposal, the strongest fix:** take "mythic ancient Japan" literally. Bleach dresses everyone in Edo/Heian codes. Go **Kofun/Asuka** (3rd–7th century) instead: straight double-edged blades (*tsurugi*, *chokutō*), *magatama* beads, bronze mirrors, tunics belted at the waist, trousers tied below the knee (*ashi-yui*), haniwa-warrior shapes. It is period-true for "far past", rare in games, and the opposite of the Bleach silhouette. A straight, broad greatsword is a different shape from a cleaver.
Lore bonus (for `WORLD_BIBLE.md`): in an age of straight swords, the sword's katana form is the first curved blade. The sword is ahead of its time.

### 3.2 🟠 "Oversized greatsword" + `weapon_back` socket = the sword drags and clips
A ~1.8 m sword on the back of a 1.70 m woman hits the ground or her calves when she runs, and crosses the hair and the cat perch. Options:
1. **Sheathed = sealed.** Out of combat the sword sits on her back in its small sealed shape (katana length or shorter). It only grows on the draw. Fixes the clipping and turns the seal into something you see.
2. Carry it diagonally, hilt over the right shoulder, tip at the left hip. Classic, still clips with long hair and the cat on the left.
3. Always drawn, no sheathe. Simplest, and the animation list has **no draw/sheathe clips** today, so this is what the game currently does.
→ Decide before the sword sheet. Option 1 is my pick; it needs two clips (draw, sheathe) added to `ANIMATION_CLIPS.md` and a gameplay rule for when she sheathes.

### 3.3 🟠 The cat on her shoulder vs two-handed overhead swings
Two-handed greatsword swings sweep both shoulders, so `cat_perch` gets cut through on every combo. Decide: the cat is spectral and phases out during attacks, or perches only out of combat and floats beside her in a fight. Either way it is a code rule (P) plus a VFX, but A needs to know where it sits, so the shoulder pad and hair don't fight it. Put the perch on the **left** shoulder (off the weapon side) whatever happens.

### 3.4 🟠 Corruption has to be on the body, and that must be planned at UV time
Corruption runs 0–100 with a rampage at 100 (`COMBAT_SPEC.md`), and pillar 3 says the sword is *felt*. Today it is only a purple HUD bar. The model needs a place to show it: marks creeping from the sword hand up the arm toward `fx_chest`. Cheapest robust way: one **grayscale mask texture** (`T_heroine_body_corruption`, where 0 = first to darken and 1 = last), so a shader threshold reveals it gradually. Costs A one extra bake if planned at UV time; costs a re-UV if added later. → **Request to A now**, even if the shader comes later.

### 3.5 🟠 The claw form isn't designed, and it may change her body
"Claw form after the taming" (`VISION.md`). If the claw is her arm or hand transforming, the arm needs extra edge loops, maybe extra bones or a separate swappable arm mesh, and that has to be known **before** the blockout locks the rig. If it is the sword changing shape, it costs her model nothing. → Decide in the vision session; it's one sentence.

### 3.6 🟡 Silhouette key is empty, and the guardians aren't designed yet
`CHARACTER_BIBLE.md` asks for 1 shape + 1 prop + 1 colour and "heroine vs guardian vs monster at 30 m in fog". The heroine is designed first, so she sets the contrast. Leave guardians room: if she is warm/asymmetric/ragged, guardians become cool/symmetric/ordered. Write that into the shape-language table in `ART_BIBLE.md` now, so the guardian pass has a target.

### 3.7 🟡 She stole the sword, but nothing on her says "thief" or "grieving"
Ghost: monsters killed her family. Tell it through costume, since the game has few words: one object from her family she still wears (a parent's tunic, cut down and resized; a sibling's cord tied in her hair); practical, worn, mismatched gear. Also a heal prop or gesture: the heal is a 54-frame clip with no defined action. **Not a gourd** (that's Sekiro's). A spirit gesture, or something from her family, ties the heal to the ghost.

## 4. Three directions to thumbnail (A picks; P only checks them against the constraints)

All three obey sections 2–3. Each is shape + prop + colour, per the silhouette key.

| | A. Haniwa outlaw (recommended) | B. Mountain hunter | C. Mourner |
|---|---|---|---|
| Idea | Kofun-era tunic and tied trousers, magatama cord, one stolen guardian shrine-ribbon worn as a trophy | Hunter of beasts (*matagi*-style): pelt over one shoulder, wrapped leggings, trophies from monsters she has killed. Fits "revenge on monsters". | White is mourning in Japan: undyed, torn cloth, darkened by the road and by corruption |
| Shape | Tight top, belt at the waist, puffed trousers tied at the knee: an hourglass with an **asymmetric** pelt or ribbon on one side | Heavy, asymmetric shoulder; lean legs: an inverted triangle | Long, narrow vertical; a torn hem |
| Back view (90% of play) | Magatama cord and tied hair; a sealed sword across the back | Pelt mass and hood | Long hair against pale cloth |
| Colour | Undyed hemp + **madder red** accent (cords, ribbon) + iron-black sword | Brown/indigo + bone + red | Off-white + soot + corruption purple |
| 30 m in fog | Good (hourglass + red accent) | Good (shoulder mass) | Best value contrast, but a pale figure + giant sword drifts toward the Bleach captain look |
| Risk | Has to stay rugged, not museum-costume | Pelt sticks out past the hurtbox; fur is expensive under Kuwahara | Closest to the Bleach ban; a white robe needs careful value work in bright zones |

**Recommendation: A**, with B's trophies from monsters as a secondary detail. It answers 3.1 at its root, gives the cat a home (the magatama is the seal motif), and the tied-trouser shape keeps the legs readable for footwork and the dodge while staying inside the hurtbox.

Proportions for all three: **~7.5 heads** (head ≈ 0.23 m at 1.70 m), hands and feet about **5–10% oversized** so the grip and footwork read at 155 px. Strong back and shoulders to sell the greatsword; no exaggerated hero musculature.

## 5. Review of the model pipeline (`requests/character_model_BRIEF.md`)

The pipeline is sound: blockout on the final rig ships first, names locked, re-export in place, in-engine sign-off. Critical notes, most important first:

1. 🔴 **Only one gate, at the very end.** Q8 dropped the silhouette and turnaround sign-offs, so the first time the gameplay constraints above are checked is the finished model. That is the most expensive point at which to find out the sword is 30 cm too long or the sleeves blow through the hurtbox. Cheap fix that keeps A's freedom: **a 10-minute gameplay-read check on the blockout**, not an approval. Drop it into the sandbox and look at three views: 4 m with the painterly filter, locked on to monster #1, 30 m in fog. P can build that check scene in `scenes/levels/sandbox/`.
2. 🟠 **Sculpt detail mostly won't survive.** Normals baked from a high-detail sculpt, at 155–330 px through a Kuwahara filter, show only big forms. Sculpt **large folds and form planes**, skip micro-detail (pores, stitching, fabric weave). Most of the sculpting time should go to silhouette and folds.
3. 🟠 **Procedural "semi-real" textures under Kuwahara.** Noise-heavy procedural materials turn into mush. Test early: take a flat-colour blockout and one procedural material swatch into the sandbox with the filter on, before texturing the whole body.
4. 🟡 **Budget: 30–60k triangles is generous at this screen size.** Aim for the low end (~30–35k) and spend the triangles on the silhouette (hair cards or volumes, cloth edges, the sword) and the deforming joints, not the face. Godot generates LODs.
5. 🟡 **T-pose.** For *this* moveset it is defensible: the greatsword lives overhead and in a forward guard, and T-pose sits between those and arms-down. The cost is the arms-down idle and run. Fine, as long as the shoulder test poses below pass.
6. 🟡 **Bones to decide before the blockout locks.** Adding bones later doesn't break anything; renaming does. Decide the names now for: hair chain (if long hair or a ponytail; Godot's `SpringBoneSimulator3D` can drive it, code side), trouser/skirt cloth bones, the sword sheath, and the root bone **`Root`**, which the animation driver expects (`ANIMATION_CLIPS.md`).
7. 🟡 **Long hair vs greatsword on the back vs cat perch.** All three compete for the same space behind her head. Short or tied-up hair removes a physics problem and a clipping problem at once.
8. 🟡 **Face: "no face close-up sheet" is right for gameplay**, but the deathblow is close. Give the face clean, simple planes and strong brows/eyes as shapes, so it reads at mid-distance. That's enough for month one.

## 6. Deformation test poses (from the real clip list)

Check the blockout skin in these before the sculpt, and the final mesh at sign-off (the brief already asks for shoulders and knees in attacks, dodge and guard):

| Pose | From clip | Watch |
|---|---|---|
| Both arms overhead, sword raised | `greatsword_light_3` wind-up | Shoulder collapse, armpit, top of the chest |
| Two-handed forward guard | `guard-loop`, `parry` | Chest pinch between the arms, elbows |
| Deep lunge | greatsword lunges, `dodge_forward` | Hip, groin, back knee, trouser cloth |
| Kneel | `rest` | Knees at 140°+, trousers through the calves |
| Twist and lean | `dodge_left/right`, `katana_light_3` | Waist, spine, belt |
| Collapse | `death`, `stagger-loop` | Neck, hair through the shoulders |
| Sword on back while running | `sprint-loop` | Sheath vs calves and hair (section 3.2) |

## 7. Decisions needed (week-2 session)

| # | Decision | Who | Blocks |
|---|---|---|---|
| 1 | Era: Kofun/Asuka straight-sword look (3.1)? | Both | Thumbnails |
| 2 | Sheathed state: sealed small form / diagonal / always drawn (3.2) | Both | Sword sheet, clip list |
| 3 | Cat during attacks: phases out / floats beside her (3.3) | Both | Shoulder design, a code rule |
| 4 | Claw form: her arm or the sword (3.5) | Both | Rig and blockout |
| 5 | Corruption mask texture in the UV plan (3.4) | A | UVs |
| 6 | Gameplay-read check on the blockout (5.1) | Both (A agrees, P builds) | Nothing; it saves rework |
| 7 | Which of directions A/B/C to thumbnail first (4) | A | Thumbnails |

After the session: P fills the heroine's silhouette key and the open fields in `CHARACTER_BIBLE.md`; A records the chosen direction and the shape-language table in `ART_BIBLE.md`.
