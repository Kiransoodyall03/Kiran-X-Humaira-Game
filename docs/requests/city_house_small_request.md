# Request to Humaira: the small common house

From: Kiran · Status: **not sent, not agreed**

P built the city's small common house by Blender script, in folders that are normally yours: `source_art/env/city_house_small/` and `assets/env/city_house_small/`. P also built three variations of it in the same folders, on Kiran's decision: grass walls, a side door, and an old patched house ([plan](../design/city/HOUSE_SMALL_VARIANTS_PLAN.md)). This covers those four houses only. The full spec is [HOUSE_SMALL_SPEC](../design/city/HOUSE_SMALL_SPEC.md).

Please answer these:

1. **Is it all right that P built it, and the three variations?** If not, you can replace the model inside `scenes/world/city/house_small.tscn`; every copy in the city updates.
2. **Door and eave height.** `ART_SPEC.md` sets 2.4 m for passages. This door is 1.66 m tall and the eaves hang to about 2.3 m. The door never opens. Is an exemption fine for closed houses?
3. **Origin.** It is at the bottom centre, not on a grid corner, so the greybox copies stayed in place. Is that fine for whole buildings?
4. **Shared materials.** Would you use the thatch and timber sheets (`MAT_city_thatch`, `MAT_city_timber`) for your own city buildings, or make your own?
5. **Three better-off houses.** On Kiran's decision P also built these, in `source_art/env/city_house_mid/` and `assets/env/city_house_mid/` ([design](../design/city/HOUSE_MID_DESIGN.md)). They reuse the small house's textures through two materials of their own. Each is 13,500–14,500 triangles, over the 1–10k in `ART_SPEC.md`. Is that all right?
6. **Two places on them that she walks under are lower than 2.4 m:** the woodworker's shed (1.92 m at its low beam) and the dues-keeper's open corner (2.30 m above its log floor). Is an exemption fine? The knotted cords, hoes, basket and hung mat are props built into the models.
