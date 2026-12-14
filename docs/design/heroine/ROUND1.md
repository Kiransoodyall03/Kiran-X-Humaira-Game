# Heroine — design round 1 (3D silhouette blockout)

Owner: P (Kiran) · Reviewer: A (Humaira) · Date: 2026-12-06 · Status: exploration, for A to react to

**What this is:** primitive 3D mannequins at true scale (1.70 m, 7.5 heads, hands and feet ~7% oversized) dressed in the three directions from `../../HEROINE_DESIGN_REVIEW.md`, rendered as colour, black silhouette and in-game screen sizes. It is a **proportion and readability test, not the art**. Shapes are crude on purpose. The brief still has Humaira drawing the real thumbnails and turnaround: use this as a starting point to react to, then throw it away.
Regenerate: these shots came from one-off calls to `kit/build.py` (`build_lineup()`, `build_pose(...)`, `render(...)`), not from a saved script; `kit/render_g.py` shows how to call them from the command line. Nothing here touches `source_art/` or `assets/`.

## The 8 variants

| | Idea |
|---|---|
| **A1** | Haniwa outlaw: belted tunic, trousers tied below the knee in red, flat top-knot, magatama cord, stolen guardian ribbon on her left hip |
| **A2** | A with a short bob, elbow sleeves, red cords crossing in an X over the back |
| **A3** | A with a long tail bound in red |
| **A4** | A1 + bone pauldron on the left shoulder (the cat's perch) + monster-horn trophies on the belt |
| **B1** | Mountain hunter: indigo tunic, pelt over the left shoulder with a hanging tail, hood down |
| **B2** | Hunter, hood up, pelt cape |
| **C1** | Mourner: long, narrow undyed robe, loose hair, torn hem |
| **C2** | Mourner with a headcloth; sword wrapped in cloth |

Every variant carries the **sealed sword** diagonally on the back, with its ring pommel above the right shoulder.

![front](lineup_front.png)
Front, A1 → C2 left to right.

![back](lineup_back.png)
Back (the view in ~90% of play). **Order is reversed:** C2 → A1 left to right.

![three-quarter back](lineup_q_back.png)
¾ rear, the usual third-person camera angle. Order reversed as above.

## Readability tests

![silhouette back](sil_back.png)
Black fill, back view (order reversed).

<img src="sil_back_155.png" width="656"> <br>
At **155 px tall**: her size on a 1080p screen while locked on to an 8 m monster.

<img src="fog_back_44.png" width="372" style="image-rendering:pixelated"> <br>
At **44 px in fog**: a guardian seeing her from 30 m (shown at 2×).

Hurtbox check (script measures every costume between knee and shoulder height): **max 0.32 m from her centre for all 8**, inside the 0.40 m hurtbox. No costume makes blades visibly "miss".

## What the tests say

1. **The ring pommel above the right shoulder is the strongest read in the whole lineup.** It survives black fill and 155 px, in every direction. → The **ring-pommel sword is her prop key**. It is also period-true (Kofun ring-pommel swords) and nothing like a guardless cleaver. Next round: a bigger ring, with the cat's seal (a magatama) inside it.
2. **A1, A2 and A3 are the same silhouette.** The red X cords and the long tail sit *inside* the outline, so black fill erases them. Lesson for every later pass: **identity has to break the outline**. Only the top-knot and A4's pauldron do.
3. **At 44 px in fog only gross shape survives: robe vs trousers.** The C robes are the one outline that stands apart. → Give the **long-robe outline to the guardian order**, not to her. A robed guardian vs a tied-trouser thief is distinguishable at 30 m, which is the checklist item in `CHARACTER_BIBLE.md`. This retires direction C for the heroine and answers the C-vs-Bleach risk at the same time.
4. **B's pelt adds an asymmetric mass that reads**, but it bulks the upper body and doubles the cat-perch problem. Its *trophies* are worth keeping. The pelt itself isn't.
5. **Arms-down poses merge the arms into the torso**, so every standing variant looks boxy. Thumbnails need a pose with space between the arms and body (below).

## Lead: A4 (Haniwa outlaw + monster trophies)

![A4 greatsword](pose_A4_gs_q_front.png) ![A4 greatsword back](pose_A4_gs_q_back.png)
Greatsword guard, left foot forward. With the sword drawn, the scabbard on her back stays empty.

![A4 silhouette](pose_A4_gs_sil.png) ![A4 katana](pose_A4_kt_q_front.png)
The guard in black fill; the same guard in katana form.

![B1 for comparison](pose_B1_gs_q_front.png)
B1 in the same guard, for comparison.

- **Greatsword:** in the guard, the tip is 1.52 m in front of her centre. The hit box (`scripts/actors/player_combat.gd`) reaches **2.6 m forward from where she stands during the active frames**, after the lunge. At full arm extension (shoulder ~0.15 + arm ~0.55 + grip-to-tip 1.63) a 1.50 m blade tips out at ~2.3 m, so it already falls a little short. **1.50 m is the minimum; 1.50–1.60 m matches the box.** Shorter and hits land on air.
- 🔴 **Katana reach doesn't match any believable blade.** `data/attacks/katana_*.tres` reach 2.2–2.4 m, but a 0.80 m blade at full extension tips out at ~1.6 m. Enemies would get hit by air 0.6 m past the tip. To match the box the blade would need ~1.4 m (not a katana). → **Fixed 2026-12-06 (P, data):** katana `reach` lowered to 1.8 / 1.8 / 2.0 m (`COMBAT_SPEC.md` updated). The enemy's ~0.4 m hurtbox leaves a little forgiveness past the tip.
- **Heavy vs light reads:** the greatsword dominates her silhouette, the katana almost disappears. That matches the combat data (18–26 f vs 8–12 f startups).
- **Still weak:** below the head the guard silhouette is generic. The pauldron and the top-knot carry everything. Round 2 needs one more outline-breaker low on the body: the ribbon trophy longer and flying, or the trouser ties as long red tails.

## Sword sheet (to scale, 10 cm ticks)

![swords](sword_sheet.png)
Left to right: A4 · greatsword form (blade 1.50 m, total 1.84 m) · katana form (blade 0.80 m, total 1.05 m) · sealed form in its straight scabbard (~1.0 m).

Proposal: **sealed = straight and small, drawn = it grows.** The sealed form is an ancient straight blade (*chokutō*). The katana form is the first curved blade in an age of straight swords. One ring pommel shared by all three forms keeps the prop key through every form switch.

## Decisions for the session with Humaira

1. Lead direction **A4**, with B's trophies and without the pelt? Or does she want to push A2/A3 so their back features break the outline?
2. **Robe outline for guardians** (point 3)? It needs a line in the shape-language table in `ART_BIBLE.md`.
3. **Ring pommel = prop key**, with the magatama seal in the ring?
4. Greatsword blade **1.50–1.60 m**, katana 0.80 m, sealed ~1.0 m.

## Round 2 (if A4 holds)
- A pose set for thumbnails: guard, mid-swing overhead, dodge, kneel at a shrine. Arms away from the body.
- Outline-breakers low on the body; a bigger ring pommel; the cat at `cat_perch` at its real size, to test the shoulder.
- A first painterly test: the flat-colour A4 rendered into the sandbox with the Kuwahara filter on (needs a temporary glb, so do it with Humaira's OK, or in a scratch project).
