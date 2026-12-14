# Guardian order blockouts (Kofun only). Capture-and-seal, never kill: staffs, sacred rope, bronze mirrors.
# Faces -Y; her right = -X. Symmetric, iron and blue-grey; every guardian wears a bronze chest mirror.
import math
from kit import ellipsoid, lathe, limb, torus, strip, box, blade
import costume as C


def chest_mirror(tag="bronze"):  # faction badge; its glint can show where they look
    lathe("mirror_badge", (0, -0.118, 1.27), (0, -0.135, 1.27), [(0, 0.055), (1, 0.05)], tag, segs=24)


def kusazuri(hem=0.55, flare=0.27, tag="iron"):  # bell-shaped armoured skirt of the haniwa warriors
    lathe("kusazuri", (0, 0.005, hem), (0, 0.005, 1.0), [(0, flare), (0.5, 0.22), (1, 0.165)], tag, sx=1.0, sy=0.85, segs=28)
    for t in (0.0, 0.33, 0.66):
        z = hem + (1.0 - hem) * t
        r = flare + (0.165 - flare) * t
        torus("kusazuri_band", (0, 0.005, z + 0.01), r, 0.009, "bronze", sy=0.85)


def tanko_short(tag="iron"):
    lathe("tanko", (0, 0.005, 0.98), (0, 0.005, 1.42), [(0, 0.15), (0.3, 0.145), (0.7, 0.17), (1, 0.13)], tag, sx=1.0, sy=0.8, segs=24)
    for z in (1.08, 1.22, 1.34):
        torus("tanko_band", (0, 0.005, z), 0.158, 0.009, "bronze", sy=0.8)
    for s in (-1, 1):  # shoulder guards
        ellipsoid("kata", (s * 0.18, 0.0, 1.40), (0.075, 0.08, 0.035), tag, rot=(0, s * -25, 0))


def beaked_helmet(tag="iron", crest="rope"):
    ellipsoid("helm", (0, 0.01, 1.63), (0.098, 0.112, 0.098), tag)
    box("helm_beak", (0, -0.14, 1.655), (0.17, 0.15, 0.024), tag, rot=(-22, 0, 0))
    lathe("shikoro", (0, 0.035, 1.49), (0, 0.02, 1.60), [(0, 0.125), (1, 0.104)], tag, sx=1.0, sy=0.95, segs=24)
    box("helm_crest", (0, 0.0, 1.77), (0.02, 0.20, 0.08), crest, rot=(-10, 0, 0))


def round_helmet(tag="iron"):
    ellipsoid("helm", (0, 0.01, 1.63), (0.096, 0.11, 0.096), tag)
    lathe("shikoro", (0, 0.03, 1.50), (0, 0.02, 1.60), [(0, 0.12), (1, 0.102)], tag, sx=1.0, sy=0.9, segs=24)


def brim_hat(tag="cloth2"):  # Kofun haniwa wide round brim: echoes the mirror disc
    lathe("hat_crown", (0, 0.02, 1.64), (0, 0.02, 1.76), [(0, 0.088), (0.7, 0.08), (1, 0.06)], tag, sy=1.1, segs=24)
    lathe("hat_brim", (0, 0.02, 1.61), (0, 0.02, 1.69), [(0, 0.23), (0.35, 0.19), (1, 0.08)], tag, segs=32)
    torus("hat_band", (0, 0.02, 1.685), 0.085, 0.01, "rope", sy=1.1)


def tall_shield(tag="wood", side=1):
    box("shield", (side * 0.27, -0.22, 0.82), (0.045, 0.52, 1.30), tag, rot=(0, 0, side * -25))
    box("shield_band", (side * 0.27, -0.22, 1.20), (0.05, 0.53, 0.04), "bronze", rot=(0, 0, side * -25))


def staff(length=1.85, tag="wood", side=-1, rope=True):
    a, b = (side * 0.29, -0.07, 0.03), (side * 0.30, -0.07, 0.03 + length)
    lathe("staff", a, b, [(0, 0.016), (1, 0.014)], tag, segs=8)
    if rope:  # sacred rope wound round the top third, paper streamers hanging
        for i in range(6):
            torus("staff_rope", (side * 0.30, -0.07, 0.03 + length * (0.68 + 0.045 * i)), 0.021, 0.008, "rope")
        for k in (-1, 1):
            strip("streamer", [(side * 0.30 + k * 0.02, -0.07, 0.03 + length * 0.95), (side * 0.30 + k * 0.05, -0.07, 0.03 + length * 0.82)],
                  [0.03, 0.025], "paper", normal=(0, 1, 0))


def rope_coil(tag="rope", side=1):
    torus("rope_coil", (side * 0.17, -0.02, 0.98), 0.075, 0.018, tag, rot=(0, 90, 0))
    torus("rope_coil2", (side * 0.17, -0.02, 0.98), 0.06, 0.016, tag, rot=(0, 90, 0))


def rope_sash(tag="rope"):  # thick sacred rope over the left shoulder to the right hip
    strip("sash", [(0.15, -0.06, 1.43), (0.02, -0.135, 1.25), (-0.13, -0.10, 1.05), (-0.15, 0.0, 1.0), (-0.05, 0.12, 1.15), (0.14, 0.07, 1.42)],
          [0.035] * 6, tag, normal=(0, -1, 0), thick=0.012)


def hand_mirror(tag="bronze", side=-1):
    jn = C.POSE["R" if side < 0 else "L"]
    h = jn["hand"]
    lathe("hand_mirror", (h[0], h[1] - 0.02, h[2] - 0.09), (h[0], h[1] - 0.035, h[2] - 0.09), [(0, 0.10), (1, 0.095)], tag, segs=28)


def leather_vest(tag="leather"):  # light slat vest for the pursuer: lean, nothing that slows a runner
    lathe("vest", (0, 0.005, 1.0), (0, 0.005, 1.42), [(0, 0.13), (0.4, 0.13), (0.8, 0.155), (1, 0.125)], tag, sy=0.82, segs=24)
    for z in (1.08, 1.18, 1.28):
        torus("vest_lace", (0, 0.005, z), 0.137, 0.006, "rope", sy=0.82)


def G1():  # shield-bearer: blocks from the front, has to be gone round
    C.sleeves(r=0.052, tag="cloth"); C.tied_trousers(tag="cloth", tie_tag="rope", wraps="cloth2"); C.boots()
    kusazuri(); tanko_short(); chest_mirror(); beaked_helmet(); tall_shield(); staff(length=1.5, rope=False)


def G2():  # binder: the fast pursuer, rope staff and capture rope
    C.sleeves(r=0.05, tag="cloth"); C.tied_trousers(tag="cloth", tie_tag="rope", wraps="cloth2"); C.boots()
    C.tunic(hem=0.82, flare=0.18, tag="cloth", belt_tag="rope"); leather_vest(); chest_mirror(); round_helmet(); staff(); rope_coil(); rope_coil(side=-1)


def G3():  # mirror-priest: robe to the ground, tall cap, detects the cat
    C.robe(tag="cloth", belt_tag="rope"); C.sleeves(r=0.06, tag="cloth"); C.boots()
    C.hair_cap(tag="hair"); brim_hat(); chest_mirror(); rope_sash(); hand_mirror()


VARIANTS = [("G1", G1), ("G2", G2), ("G3", G3)]
PAL_G = dict(C.PAL_A, cloth=(0.22, 0.27, 0.33), cloth2=(0.30, 0.32, 0.35), iron=(0.30, 0.30, 0.32), bronze=(0.55, 0.40, 0.20),
             rope=(0.80, 0.74, 0.58), leather=(0.30, 0.22, 0.15), paper=(0.92, 0.91, 0.87), wood=(0.40, 0.30, 0.20), hair=(0.05, 0.045, 0.045))
