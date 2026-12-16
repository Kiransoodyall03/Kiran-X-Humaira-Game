# Request to Humaira: the small common house

From: Kiran · Status: **not sent, not agreed**

P built the city's small common house by Blender script, in folders that are normally yours: `source_art/env/city_house_small/` and `assets/env/city_house_small/`. P also built three variations of it in the same folders, on Kiran's decision: grass walls, a side door, and an old patched house ([plan](../design/city/HOUSE_SMALL_VARIANTS_PLAN.md)). This covers those four houses only. The full spec is [HOUSE_SMALL_SPEC](../design/city/HOUSE_SMALL_SPEC.md).

Please answer these:

1. **Is it all right that P built it, and the three variations?** If not, you can replace the model inside `scenes/world/city/house_small.tscn`; every copy in the city updates.
2. **Door and eave height.** `ART_SPEC.md` sets 2.4 m for passages. This door is 1.66 m tall and the eaves hang to about 2.3 m. The door never opens. Is an exemption fine for closed houses?
3. **Origin.** It is at the bottom centre, not on a grid corner, so the greybox copies stayed in place. Is that fine for whole buildings?
4. **Shared materials.** Would you use the thatch and timber sheets (`MAT_city_thatch`, `MAT_city_timber`) for your own city buildings, or make your own?
