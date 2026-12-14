# 1.70 m heroine mannequin, ~7.5 heads, hands/feet ~7% oversized. Faces -Y. Her right = -X.
# A pose gives per-side joints: R (x<0) and L (x>0).
from kit import ellipsoid, lathe, limb


def _mirror(side):
    return {k: ((-v[0], v[1], v[2]) if isinstance(v, tuple) else v) for k, v in side.items()}


_L = dict(shoulder=(0.175, 0.0, 1.385), elbow=(0.235, 0.035, 1.105), wrist=(0.27, 0.0, 0.86), hand=(0.278, -0.008, 0.77),
          hip=(0.09, 0.0, 0.88), knee=(0.10, -0.01, 0.48), ankle=(0.11, 0.02, 0.08), foot_yaw=0)
STAND = dict(L=_L, R=_mirror(_L))

# Two-handed guard with the greatsword, left foot forward. Grip centre and blade direction for the sword.
GUARD = dict(
    R=dict(shoulder=(-0.175, 0.0, 1.385), elbow=(-0.22, -0.12, 1.13), wrist=(-0.0575, -0.2775, 1.043), hand=(-0.018, -0.338, 1.053),
           hip=(-0.09, 0.0, 0.88), knee=(-0.11, 0.13, 0.49), ankle=(-0.13, 0.30, 0.08), foot_yaw=35),
    L=dict(shoulder=(0.175, 0.0, 1.385), elbow=(0.20, -0.04, 1.11), wrist=(0.025, -0.165, 0.944), hand=(-0.025, -0.225, 0.954),
           hip=(0.09, 0.0, 0.88), knee=(0.11, -0.19, 0.49), ankle=(0.12, -0.25, 0.08), foot_yaw=-5),
    grip=(-0.02, -0.30, 1.02), blade_dir=(0.05, -0.75, 0.66),
)


def mannequin(p=STAND, skin="skin", bust=True):
    ellipsoid("head", (0, 0.005, 1.588), (0.074, 0.093, 0.112), skin)
    ellipsoid("jaw", (0, -0.025, 1.508), (0.056, 0.058, 0.05), skin)
    limb("neck", (0, 0.012, 1.395), (0, 0.0, 1.52), 0.052, 0.046, skin, joint=False)
    ellipsoid("trap", (0, 0.018, 1.40), (0.155, 0.06, 0.045), skin)
    ellipsoid("ribs", (0, 0.0, 1.275), (0.132, 0.092, 0.165), skin)
    if bust:
        for s in (-1, 1):
            ellipsoid("bust", (s * 0.062, -0.058, 1.255), (0.058, 0.048, 0.052), skin)
    ellipsoid("waist", (0, 0.005, 1.085), (0.112, 0.078, 0.12), skin)
    ellipsoid("pelvis", (0, 0.012, 0.935), (0.162, 0.105, 0.12), skin)
    for side in ("R", "L"):
        j = p[side]
        ellipsoid("delt", j["shoulder"], (0.056, 0.056, 0.058), skin)
        limb("uarm", j["shoulder"], j["elbow"], 0.047, 0.037, skin)
        limb("farm", j["elbow"], j["wrist"], 0.041, 0.028, skin, mid=0.043)
        ellipsoid("hand", j["hand"], (0.034, 0.05, 0.075), skin)
        limb("thigh", j["hip"], j["knee"], 0.088, 0.054, skin, mid=0.084)
        limb("calf", j["knee"], j["ankle"], 0.053, 0.034, skin, mid=0.058)
        an = j["ankle"]
        ellipsoid("foot", (an[0], an[1] - 0.065, 0.042), (0.046, 0.128, 0.042), skin, rot=(0, 0, j["foot_yaw"]))
