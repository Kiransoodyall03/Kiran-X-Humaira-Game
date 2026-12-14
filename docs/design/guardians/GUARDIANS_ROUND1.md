# Guardian order — design round 1 (3D silhouette blockout)

Owner: P (Kiran) · Reviewer: A (Humaira) · Date: 2026-12-07 · Status: exploration, for A to react to

**What this is:** true-scale primitive blockouts (same 1.70 m mannequin as `../heroine/ROUND1.md`) of the guardian order, tested next to the heroine (A5) as colour, black silhouette, and at in-game screen sizes. Kofun-only references (decided 2026-12-07: Japanese sources only). It is a readability test, **not the art**. Regenerate from the repo root with `blender -b --factory-startup --python docs/design/heroine/kit/render_g.py` (renders go to `docs/design/heroine/kit/out3/`).

**A5** = A4 refined from the Kofun research: short red skirt (*mo*), comb, bracers, ward paint, deer-bone charms. Not yet reviewed.

## The brief the design answers
From `VISION.md` and `WORLD_BIBLE.md`:
- **They must not kill her: her death frees the cat.** So no killing blades. Their gear is for **capture and sealing**: staffs, sacred rope, bronze mirrors.
- **Stealth is the guardian half of the game** (pillar 2). The player plans routes around them, so each role has to read **at 30 m in fog** before it reads up close.
- **Opposite of her in every axis:** she is asymmetric, warm (hemp and madder red), scavenged, bare-headed. They are **symmetric, cool (iron, blue-grey), issued uniform, helmeted or hatted**.
- **Palette rule:** no black-and-white pairing. A black-and-white uniform order hunting with blades is the Bleach soul-reaper look. Use blue-grey + iron + bronze + undyed rope.

## Three roles

| | G1 Shield-bearer | G2 Binder | G3 Mirror-priest |
|---|---|---|---|
| Role in stealth | Blocks a front; you go round it or past it | The fast pursuer once she is seen | Detects the cat's presence; calls the others |
| Silhouette key | **Big rectangle** (tall wooden shield) + beaked helmet with crest | **Vertical line** (rope-wound staff) + lean body + round helmet | **Bowl brim** + robe to the ground + **disc** (hand mirror) |
| Body | Riveted iron cuirass (*tankō*), bell-shaped armoured skirt, shoulder guards, tied trousers | Short tunic, light laced leather vest, tied trousers, a capture rope coiled on each hip | Long robe, sacred rope sash over the shoulder, no armour |
| Kofun source | Haniwa armoured warriors; tall shield (*tate*) haniwa | Haniwa foot soldiers, lighter kit | Haniwa men in wide round-brimmed hats; bronze mirrors as ritual tools |
| Carries | Shield, short staff | 1.85 m staff, top third wound with sacred rope and paper streamers | Bronze hand mirror |

**Faction badge:** every guardian wears a **bronze mirror on the chest**. Proposal for code later: its glint can mark where a guardian is looking, a diegetic sightline for stealth.

![colour, three-quarter front](g_q_front.png)
Left to right: heroine A5 (reference) · G1 shield-bearer · G2 binder · G3 mirror-priest.

![front](g_front.png) ![back](g_back.png)
Front, and back (order reversed in the back view).

## Readability tests

![silhouette front](g_sil_front.png)
Black fill, front.

![silhouette three-quarter back](g_sil_q_back.png)
Black fill, ¾ rear (order reversed: G3 · G2 · G1 · heroine).

<img src="g_sil_front_155.png" width="474"> <br>
**155 px** (locked-on screen size).

<img src="g_fog_front_44.png" width="268" style="image-rendering:pixelated"> <br>
**44 px in fog** (30 m), shown at 2×.

Hurtbox: every body stays within **0.32 m** of its centre (carried shields, staffs and mirrors excluded, like her sword), inside the 0.40 m human hurtbox and the 0.4 m HumanNav agent radius.

## What the tests say
1. **All four read apart at 155 px**: ring pommel + asymmetry (her), rectangle (G1), staff line (G2), brim + disc (G3).
2. **At 30 m, G1's shield and G3's brim survive; G2 vs the heroine is the weakest pair.** Only the staff separates them. That's acceptable for a pursuer (it's moving and alerted when it matters), but the staff must never be stowed.
3. **Iteration log** (what failed and was fixed in this round):
   - Binder first had the same cuirass and bell skirt as the shield-bearer and read as "shield-bearer without a shield". Now lean, so it looks fast.
   - The beaked helmet read as a generic samurai bell (or Darth Vader) from the front. The beak is now longer and upturned, the neck guard narrower, the crest taller.
   - The priest first had a pointed tall cap (mitre and hood connotations), then a flat brim that read as a Western pilgrim hat. Now a drooping bowl brim, as on haniwa.

## Production notes for the 3D models (A)
- **Share the heroine's skeleton.** Guardians are human-size, on SkeletonProfileHumanoid, so every heroine locomotion clip retargets to them. One rig, three costumes, male and female body variants. Big saving.
- **Modular kit:** one base body + swappable pieces (cuirass, bell skirt, vest, robe, three headgear, shield, staff, mirror) gives many guardians from few assets. Budget suggestion: 15–25k triangles each (they're never as close as her deathblow camera).
- **Rigid armour:** the cuirass, bell skirt and shoulder guards are rigid. Skin the cuirass to the chest bones only, hang the bell skirt plates on 4–6 bones, and keep nothing rigid across the shoulder joint.
- **Ropes and streamers** are the only soft parts. Keep them short; streamers can be 2–3 bone chains.

## Traps (from the research, for the naming session)
- **Never use "kidō"**. It's the historical term for Himiko's magic *and* a banned Bleach term.
- **Don't call any monster "tsuchigumo"**. In the old chronicles it was also a slur for local peoples who resisted Yamato rule.
- Real kami (Amaterasu, Susanoo, Izanagi and Izanami) and the imperial regalia (Kusanagi, Yata no Kagami) stay out of names and designs (`NAMING.md` rule 2). The guardians' mirrors must not be *the* mirror.

## Decisions for the session with Humaira
1. Three roles (shield-bearer, binder, mirror-priest) as the guardian roster for the vertical slice?
2. The chest mirror as the faction badge, and its glint as the sightline (P later, in code)?
3. Shared humanoid rig + modular costume kit for all guardians?
4. Palette: blue-grey + iron + bronze + rope, never black-and-white?
