# People of the Outer ring, rough blockouts, made with town.py's parts. Design: docs/design/city/OUTER_RING_CAMPS.md, section 5.
# Shared marks: a hide or a rag worn over the shoulders, bandages, loads tied on with rope, nothing that matches.
import math
from mathutils import Vector
import costume as C
import kit
from kit import box, ellipsoid, lathe, limb, strip, torus
from town import (DOWN, FIGURES, FRONT, HIP, HUG, OUT, POLE, SEATED, SHOULDER, UP, WIDE, YOKE, BAST, DARK, HEMP, MUD, STRAW, TAN, WALNUT, _arm, apron, baby_back,
                  back_frame, basket, beard, build, bundle, cone_hat, door_bar, drop, forehead_strap, hair, headcloth, hem_band, jar, lap, loose_trousers, over, patch, poncho,
                  rod, sit, stand, straw_cape, warp, wrap_one)

HIDE, SMOKED, ASHEN, LINEN = "#6E5238", "#453628", "#8A8276", "#CFC6B0"


def shawl(tag="patch", low=1.12):  # a hide over the shoulders, longer on one side
    lathe("cap", (0, 0.01, low), (0, 0.01, 1.475), [(0, 0.225), (0.5, 0.215), (0.85, 0.15), (1, 0.085)], tag, sy=0.80, segs=20)
    strip("cap_end", [(0.10, -0.165, low + 0.05), (0.13, -0.18, low - 0.16)], [0.20, 0.09], tag, normal=(0, 1, 0), thick=0.01)


def bandage(where, side="R"):
    j = C.POSE[side]
    a, b = {"arm": ("elbow", "wrist"), "shin": ("knee", "ankle")}[where]
    for k in range(4):
        p = C._lerp(j[a], j[b], 0.16 + 0.2 * k)
        q = C._lerp(j[a], j[b], 0.34 + 0.2 * k)
        limb("sl_f" if where == "arm" else "bandage", p, q, 0.052 - 0.004 * k, 0.050 - 0.004 * k, "pale", joint=False)


def kogare():  # the watch: a smouldering rope in a clay pot, a clapper board
    stand(_arm((-0.27, -0.08, 1.13), (-0.26, -0.30, 1.12), (-0.26, -0.36, 1.13)), DOWN)
    poncho(hem=0.46, flare=0.20); shawl(); bandage("shin", "L")
    hair("back", "grey")
    jar((-0.26, -0.38, 0.84), 0.20, 0.12, "clay2")
    rod("handle", (-0.26, -0.38, 1.02), (-0.26, -0.38, 1.18), 0.012, "rope")
    ellipsoid("ld_coal", (-0.26, -0.38, 1.045), (0.05, 0.05, 0.03), "ember")
    for k in range(3):
        ellipsoid("ld_smoke", (-0.24 + 0.03 * k, -0.37, 1.30 + 0.14 * k), (0.035 + 0.015 * k, 0.03, 0.06), "ash")
    for r in (0.15, 0.12):
        torus("ld_rope", (0.10, 0.17, 1.18), r, 0.022, "rope", rot=(80, 0, 0))
    box("ld_clapper", (0.235, -0.04, 0.80), (0.05, 0.16, 0.34), "wood2")
    build(0.98, 0.95)


def tsugi():  # Hineri's husband: two clay baskets on a pole
    stand(SHOULDER, DOWN)
    wrap_one(0.58); hem_band(0.58, 0.16, 0.203, "mud")
    hair("loops"); beard(long=0.0)
    rod("pole", (-0.82, -0.05, 1.47), (0.82, -0.05, 1.50), 0.022)
    for s in (-1, 1):
        for t in (-0.11, 0.11):
            rod("cord", (s * 0.74, -0.05, 1.47), (s * 0.74 + t, -0.05, 0.62), 0.007, "rope")
        basket((s * 0.74, -0.05, 0.42), 0.24, 0.19, "reed2", "clay2")
    build(1.0, 1.0, bend=0.05)


def hotori():  # owner of the third ruin: the door bar, and no door
    stand(HUG, HUG)
    poncho(hem=0.40, flare=0.205); patch(0.07, 0.72, 0.14, 0.16); over(0.80)
    hair("none", "grey"); beard("grey", 0.09)
    door_bar((0.02, -0.46, 1.22), 1.45, (0, -62, 0), "pale")
    for s in (-1, 1):  # a broom tied on behind
        rod("broom", (0.16, 0.16, 0.55), (-0.12, 0.17, 1.75), 0.014)
    bundle((0.18, 0.165, 0.50), (0.34, 0.06), "grass", axis=(0.23, 0, 1))
    build(0.92, 0.95, bend=0.30)


def hirou():  # twelve, and a sledge bigger than she is
    stand(_arm((-0.24, 0.06, 1.16), (-0.18, 0.20, 1.05), (-0.16, 0.24, 1.02)), DOWN)
    poncho(hem=0.62, flare=0.18); patch(-0.05, 0.82, 0.15, 0.13); hair("loose")
    torus("belt", (0, 0.0, 1.20), 0.15, 0.018, "rope", sy=0.8)
    build(0.80, 0.78, bend=0.16)
    for s in (-1, 1):
        rod("drag", (s * 0.10, 0.10, 0.90), (s * 0.30, 0.95, 0.22), 0.012, "rope")
        rod("runner", (s * 0.34, 0.85, 0.24), (s * 0.40, 2.30, 0.05), 0.04)
    for y in (1.1, 1.5, 1.9, 2.2):
        box("ld_slat", (0, y, 0.20 - 0.05 * (y - 1)), (0.86, 0.10, 0.03), "wood3")
    jar((-0.18, 1.25, 0.22), 0.44, 0.19, "clay"); basket((0.20, 1.35, 0.20), 0.30, 0.20, "reed", "metal")
    for k, (x, h) in enumerate(((-0.22, 1.25), (0.02, 1.55), (0.20, 1.05))):
        box("ld_board", (x, 1.95, h / 2 + 0.14), (0.20, 0.05, h), ("wood2", "wood", "wood3")[k], rot=(-14, 6 - 6 * k, 0))


def ukon():  # healer: strips drying over both shoulders
    stand(FRONT, FRONT)
    poncho(hem=0.42, flare=0.205); apron()
    hair("back"); headcloth()
    for s in (-1, 1):
        for k in range(3):
            x = s * (0.085 + 0.045 * k)
            strip("sling", [(x, 0.13, 1.02 + 0.07 * k), (x, 0.10, 1.38), (x, 0.0, 1.475 - 0.02 * k), (x, -0.125, 1.33), (x, -0.17, 0.98 - 0.09 * ((k + (s > 0)) % 3))], [0.040] * 5, "pale", normal=(0, 1, 0), thick=0.01)
    lathe("ld_bowl", (0, -0.36, 1.06), (0, -0.36, 1.17), [(0, 0.06), (0.6, 0.15), (1, 0.17)], "clay2", segs=20)
    ellipsoid("ld_fill", (0, -0.36, 1.165), (0.15, 0.15, 0.015), "leaf")
    build(1.02, 0.98)


def nigari():  # salt boiler: a flat pan on his back, white forearms
    p = stand(FRONT, HIP)
    wrap_one(0.56); hair("knot"); beard(long=0.03); headcloth()
    for s in ("R", "L"):
        limb("dyed", p[s]["elbow"], p[s]["wrist"], 0.046, 0.035, "pale"); ellipsoid("dyed_hand", p[s]["hand"], (0.037, 0.053, 0.078), "pale")
    lathe("ld_pan", (0, 0.20, 1.12), (0, 0.32, 1.14), [(0, 0.44), (0.7, 0.40), (1, 0.30)], "clay2", segs=28)
    for s in (-1, 1):
        strip("ld_strap", [(s * 0.14, 0.17, 1.42), (s * 0.13, -0.07, 1.43), (s * 0.15, -0.11, 1.22), (s * 0.18, 0.12, 1.02)], [0.04] * 4, "rope", normal=(0, 1, 0), thick=0.01)
    basket((-0.10, -0.36, 1.02), 0.12, 0.10, "reed", "pale")
    build(1.06, 1.01)


def uguisu():  # lookout: turned half away, a hand behind the good ear
    stand(_arm((-0.30, -0.02, 1.38), (-0.17, -0.02, 1.58), (-0.13, 0.0, 1.62)), POLE)
    poncho(hem=0.68, flare=0.185); shawl("patch2", 1.20); loose_trousers("cloth3"); hair("back")
    torus("headcloth", (0, 0.01, 1.62), 0.088, 0.026, "pale", sy=1.12, rot=(0, 24, 0))
    rod("staff", (0.29, -0.31, 0.02), (0.29, -0.31, 2.25), 0.017)
    strip("ld_rag", [(0.30, -0.31, 2.18), (0.48, -0.30, 2.10), (0.66, -0.31, 2.14)], [0.17, 0.14, 0.05], "pale", normal=(0, 1, 0), thick=0.008)
    rod("whistle", (0.03, -0.14, 1.28), (0.09, -0.14, 1.27), 0.014, "bone")
    build(0.90, 0.99)


def ushio():  # Hanagi's cousin: the ox's rope, hay on his back, thinner than the ox
    stand(OUT, SHOULDER)
    poncho(hem=0.50, flare=0.18); patch(0.05, 0.75, 0.13, 0.14, "patch2"); hair("knot"); beard(long=0.06)
    bundle((0, 0.27, 1.42), (0.95, 0.19), "grass")
    for i in range(10):
        x = -0.45 + 0.1 * i
        strip("ld_wisp", [(x, 0.32, 1.28), (x * 1.05, 0.36, 1.08 - 0.05 * (i % 3))], [0.05, 0.015], "grass", normal=(0, 1, 0))
    rod("lead", (-0.47, -0.13, 0.93), (-0.95, -0.10, 0.70), 0.012, "rope")
    for r in (0.13, 0.10):
        torus("ld_coil", (0.20, -0.06, 0.92), r, 0.016, "rope", rot=(0, 80, 0))
    build(0.94, 1.02, bend=0.12)


def todome():  # stake cutter: points up like a crown
    stand(SHOULDER, DOWN)
    wrap_one(0.50); hair("loops"); beard(long=0.02); bandage("arm", "L")
    for i in range(7):
        x = -0.24 + 0.08 * i
        top = 2.10 + 0.14 * (3 - abs(3 - i)) + 0.05 * (i % 2)
        rod("stake", (x * 0.5, 0.20, 0.80), (x * 1.5, 0.24, top - 0.20), 0.030, "wood2")
        rod("point", (x * 1.5, 0.24, top - 0.20), (x * 1.56, 0.242, top), 0.030, "bark", 0.004)
    for z in (1.05, 1.45):
        torus("ld_tie", (0, 0.20, z), 0.16, 0.018, "rope", sy=0.5)
    rod("adze", (0.24, -0.03, 0.62), (0.24, -0.05, 1.02), 0.016); box("ld_adze_head", (0.24, -0.10, 0.64), (0.045, 0.20, 0.06), "metal")
    build(1.10, 1.0)


def sabaki():  # butcher and trader: sacking sleeves, a side over the shoulder
    p = stand(SHOULDER, HIP)
    poncho(hem=0.46, flare=0.21, caps=False); apron(hem=0.40)
    for s in ("R", "L"):
        limb("sl_u", p[s]["shoulder"], p[s]["elbow"], 0.066, 0.060, "reed2"); limb("sl_f", p[s]["elbow"], p[s]["wrist"], 0.060, 0.048, "reed2")
    hair("back"); headcloth()
    lathe("ld_side", (-0.20, -0.20, 1.02), (-0.22, 0.24, 1.18), [(0, 0.05), (0.2, 0.12), (0.5, 0.15), (0.8, 0.13), (1, 0.05)], "meat", segs=14)
    warp(lambda c: Vector((c.x, c.y, c.z + 0.42 - 1.6 * (c.y - 0.0) ** 2)), [o for o in kit.ROOT.children if o.name.startswith("ld_side")])
    box("ld_knife", (0.19, -0.13, 0.90), (0.03, 0.02, 0.22), "metal"); box("ld_knife_grip", (0.19, -0.13, 1.05), (0.035, 0.03, 0.10), "wood2")
    build(1.10, 1.0)


# ---------- eight types ----------
def o_refugee():
    stand(SHOULDER, SHOULDER); poncho(hem=0.52, flare=0.20); shawl(low=1.20); hair("back"); back_frame(2.05)
    bundle((0, 0.36, 1.10), (0.80, 0.20), "patch"); bundle((0, 0.36, 1.50), (0.95, 0.15), "reed"); jar((0.10, 0.34, 1.66), 0.30, 0.14, "clay2")
    rod("rolled", (-0.50, 0.30, 1.92), (0.50, 0.32, 1.98), 0.07, "reed2")
    build(1.0, 0.98, bend=0.30)


def o_child():
    dz = sit(0.12, FRONT, FRONT, knees_up=True, spread=0.10)
    shawl("patch", 0.95); hair("loose")
    lathe("ld_bowl", (0, -0.34, 1.08), (0, -0.34, 1.15), [(0, 0.05), (1, 0.10)], "clay", segs=16)
    drop(dz); build(0.80, 0.70)


def o_bandaged():
    stand(POLE, HUG); poncho(hem=0.50, flare=0.20); bandage("shin", "R"); bandage("arm", "L")
    hair("loops"); torus("headcloth", (0, 0.01, 1.635), 0.088, 0.032, "pale", sy=1.14, rot=(0, -14, 0))
    rod("staff", (-0.29, -0.31, 0.02), (-0.29, -0.31, 1.55), 0.02); rod("fork", (-0.42, -0.31, 1.55), (-0.16, -0.31, 1.56), 0.02)
    build(1.0, 0.98, bend=0.10)


def o_water():
    stand(YOKE, YOKE); poncho(hem=0.56, flare=0.19); hair("back")
    rod("pole", (-0.78, 0.04, 1.52), (0.78, 0.04, 1.52), 0.022)
    for s in (-1, 1):
        rod("cord", (s * 0.70, 0.04, 1.52), (s * 0.70, 0.04, 0.98), 0.010, "rope"); jar((s * 0.70, 0.04, 0.56), 0.44, 0.17, ("clay", "clay2")[s > 0])
    build(0.94, 0.97)


def o_trader():
    dz = sit(0.14, FRONT, _arm((-0.30, -0.06, 1.14), (-0.30, -0.30, 1.02), (-0.30, -0.36, 1.0)), spread=0.26)
    poncho(hem=0.84, flare=0.20); lap(); shawl("patch2", 1.16); hair("knot"); beard(long=0.02)
    box("ld_mat", (0, -0.62, dz + 0.02), (1.25, 0.70, 0.025), "reed")
    for x, h, t in ((-0.45, 0.20, "clay"), (-0.18, 0.15, "clay2"), (0.42, 0.24, "clay")):
        jar((x, -0.60, dz + 0.03), h, h * 0.42, t)
    for k in range(4):
        box("ld_scrap", (0.02 + 0.09 * k, -0.72, dz + 0.045), (0.05, 0.22, 0.02), "metal", rot=(0, 0, 12 * k))
    drop(dz)


def o_watcher():
    stand(POLE, POLE); poncho(hem=0.48, flare=0.20); straw_cape(0.70, 0.27); hair("loose")
    rod("spear", (0.0, -0.36, 0.02), (0.0, -0.36, 2.10), 0.02); rod("spear_tip", (0, -0.36, 2.10), (0, -0.36, 2.34), 0.026, "bark", 0.003)
    build(1.0, 1.0, bend=0.16)


def o_scraper():
    stand(FRONT, FRONT, WIDE); wrap_one(0.58); apron("patch", 0.46); hair("loops")
    strip("ld_hide", [(0, -0.44, 1.52), (0, -0.46, 1.10), (0, -0.42, 0.62), (0, -0.30, 0.30)], [0.62, 0.80, 0.66, 0.90], "pelt", normal=(0, 1, 0), thick=0.012)
    rod("beam", (-0.55, -0.42, 1.54), (0.55, -0.42, 1.54), 0.03)
    build(1.08, 0.98, bend=0.14)


def o_driver():
    stand(OUT, UP); poncho(hem=0.60, flare=0.19); hem_band(0.60, 0.18, 0.203, "mud"); hair("loops"); cone_hat(r=0.22)
    rod("switch", (0.23, -0.04, 1.75), (0.85, -0.20, 2.25), 0.012, "wood", 0.004)
    build(0.96, 0.96)


_RAG = dict(patch=HIDE, patch2=SMOKED, pale=LINEN, ember="#E0A030", meat="#6B5238")
NAMED = dict(
    Kogare=(kogare, dict(_RAG, cloth=DARK), 1.1, 0), Tsugi=(tsugi, dict(_RAG, cloth=TAN), 2.0, 0), Hotori=(hotori, dict(_RAG, cloth=BAST, cloth2=MUD), 1.5, 0),
    Hirou=(hirou, dict(_RAG, cloth=HEMP), 4.3, -68), Ukon=(ukon, dict(_RAG, cloth=MUD), 1.05, 0), Nigari=(nigari, dict(_RAG, cloth=ASHEN, skin="#B38360"), 1.2, 30),
    Uguisu=(uguisu, dict(_RAG, cloth=BAST, cloth3=WALNUT), 1.4, 40), Ushio=(ushio, dict(_RAG, cloth=WALNUT), 1.7, 0), Todome=(todome, dict(_RAG, cloth=TAN), 1.25, 0),
    Sabaki=(sabaki, dict(_RAG, cloth=STRAW, band=SMOKED), 1.1, -30))
TYPES = dict(
    Refugee=(o_refugee, dict(_RAG, cloth=MUD), 1.3, 50), FireChild=(o_child, dict(_RAG, cloth=HEMP), 0.9, 0), Bandaged=(o_bandaged, dict(_RAG, cloth=TAN), 1.1, 0),
    CampWater=(o_water, dict(_RAG, cloth=HEMP), 1.8, 0), MatTrader=(o_trader, dict(_RAG, cloth=BAST), 1.5, 0), Watcher=(o_watcher, dict(_RAG, cloth=DARK), 1.0, 0),
    Scraper=(o_scraper, dict(_RAG, cloth=WALNUT, pelt="#8A6444"), 1.4, 0), PigDriver=(o_driver, dict(_RAG, cloth=ASHEN), 1.4, 0))
FIGURES.update(NAMED)
FIGURES.update(TYPES)
SEATED |= {"FireChild", "MatTrader"}
