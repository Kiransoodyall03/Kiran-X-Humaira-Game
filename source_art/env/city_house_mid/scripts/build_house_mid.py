"""Builds the Common ring's three better-off houses (docs/design/city/HOUSE_MID_DESIGN.md) in Blender 5.2.

    python -I source_art/characters/guardian/scripts/blender_run.py source_art/env/city_house_mid/scripts/build_house_mid.py corner|lean|hood

corner = dues-keeper, lean = woodworker, hood = guardian's family. Writes assets/env/city_house_mid/SM_city_house_mid_<kind>.glb
(one mesh, surfaces city_thatch and city_timber) and _cache/house_<kind>.blend. Exits 1 if a check fails (the glb is then not written).

The parts, UV bands and sheets are the small house's own: this file imports city_house_small/scripts/build_house.py and
build_textures.py's sheets are reused as they are. Blender metres, Z up, front = -Y = Godot +Z, origin at the bottom centre.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(REPO, "source_art/env/city_house_small/scripts"))
from build_house import *  # noqa: E402,F403  (rng and parts are shared with it)

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(os.path.dirname(HERE), "_cache")
SIZES = {"corner": (3.5, 2.75), "lean": (3.25, 3.0), "hood": (3.5, 3.0)}  # half the wall box
kind = next((a for a in sys.argv if a in SIZES), None) or sys.exit(__doc__)
OUT = os.path.join(REPO, "assets/env/city_house_mid/SM_city_house_mid_%s.glb" % kind)
rng.seed({"corner": 1301, "lean": 1302, "hood": 1303}[kind])
HX, HY = SIZES[kind]
EAVE, TOP, OV, T = 2.85, 5.45, 0.50, 0.42
BX, BY = 0.9, -0.55  # corner: the open corner runs from here to the front right
JIT = 0.6 if kind == "hood" else 1.0  # the guardian's family keeps the neatest thatch
ROUND |= {"knot", "mat_roll", "ridge_roll"}
small_pole = pole


def pole(name, *args, **kw):
    ROUND.add(name)  # every stick is shaded round
    small_pole(name, *args, **kw)


def shift(build, dx=0, dy=0, dz=0, turn=0):
    first = len(parts); build(); c, s = [(1,0),(0,1),(-1,0),(0,-1)][turn]
    for p in parts[first:]:
        p.verts = [Vector((c*v.x - s*v.y + dx, s*v.x + c*v.y + dy, v.z + dz)) for v in p.verts]

class Slope:
    def __init__(s, E, z0, z1): s.E, s.z0 = E, z0; s.L = math.hypot(E, z1 - z0); s.c, s.s = E / s.L, (z1 - z0) / s.L; s.z1 = z1
    def __call__(s, q, o, side=1): return side * (s.E - s.c*q + s.s*o), s.z0 + s.s*q + s.c*o

def section(L, T, nc):
    c = L / nc; sec = [(0,-T,"eave",0),(-0.01,-T/2,"eave",0),(-0.02,0.01,"eave",0),(0.05,0.04,"lip",0)]
    for k in range(1, nc): sec += [(k*c-0.06,-0.06,"trough",k),(k*c-0.03,0.01,"nose",k),(k*c+0.05,0.04,"lip",k)]
    return sec
def vseg(sec, k, T):
    kd, c = sec[k][2], sec[k][3]; f = "field_a" if c % 2 == 0 else "field_b"
    if kd == "lip": return f, 0.80, 0.0
    if kd == "nose" or k == 2: return f, 0.885, 0.80
    if kd == "eave": return ("cut", 0.30 - T/2, 0.30) if k == 0 else ("cut", 0.30, 0.30 - T/2)
    return "cut", 0.10, 0.18

def gable_thatch(E, z0, z1, le, lr, T, nc, st, wx, wz):
    """ridge along y"""
    S = Slope(E, z0, z1); sec = section(S.L, T, nc); n = len(sec); p = Part("thatch", TH)
    ts = [-1 + 2*k/(st-1) for k in range(st)]; sag = [0.04*t*t - 0.02 for t in ts]
    rag = {(sd, c): [(jit((0.04 if c == 0 else 0.028)*JIT), jit(0.012*JIT)) for _ in ts] for sd in (1,-1) for c in range(nc)}
    rows = []
    for k, t in enumerate(ts):
        r = []
        for sd in (1, -1):
            col = []
            for (s, o, kd, c) in sec:
                ds, do = rag[sd, c][k]
                if kd == "trough": ds, do = ds*0.5, 0
                x, z = S(s+ds, o+do, sd); f = min(max(s,0)/S.L, 1)
                col.append((x, 0, z + f*sag[k]))
            r.append(col)
        ring = r[0] + [(0, 0, z1 - 0.06 + sag[k])] + r[1][::-1] + [(x, 0, z) for x, z in ((-wx, wz), (0, z1 - T/S.c*0.95), (wx, wz))]
        rows.append([(x, t*(le+(lr-le)*(z-z0)/(z1-z0)), z) for x, _y, z in ring])  # a flat cut, or its straw creases
    u0 = [rng.uniform(0,4) for _ in range(9)]
    def uv(k, i, j):
        y = rows[k][j % len(rows[k])][1]
        if i >= 2*n: return u0[8]+y, band_v("field_a", 0.05 if j == i else 0.75)
        left = i >= n; q = 2*n - i - 1 if left else i
        q = min(max(q,0), n-1); b, lo, hi = vseg(sec, q, T)
        return u0[sec[q][3]] + y, band_v(b, (hi if (j > i) != left else lo))
    p.loft(rows, uv, lambda _e, _i, _co: (0, 0))
    m = len(rows[0]); del p.faces[(st-1)*m:]       # the cut ends, a half at a time: each runs up its own slope, or the straw smears at the ridge
    for k in (0, st-1):
        for sd, half in ((1, [*range(n+1), m-2, m-1]), (-1, range(n, m-1))):
            cos = [p.verts[k*m+q] for q in half]
            for t in tessellate_polygon([cos]):
                p.faces.append((tuple(k*m+half[q] for q in t), tuple(((E-sd*cos[q].x)*S.c + (cos[q].z-z0)*S.s + 1 - sd, band_v("cut", .03 + .62*((E-sd*cos[q].x)*S.s - (cos[q].z-z0)*S.c + .05))) for q in t)))
    return S

def hip_thatch(EX, EY, RH, z0, z1, T, nc, wx, wy, wz, nx=26, ny=20):
    """closed rings round the house; every corner is a convex hip, no valley"""
    SF, SS = Slope(EY, z0, z1), Slope(EX - RH, z0, z1); p = Part("thatch", TH); N = 2*(nx+ny)
    def base(k): # side, fraction along side -1..1
        if k < nx: return 0, -1 + 2*k/nx
        if k < nx+ny: return 1, -1 + 2*(k-nx)/ny
        if k < 2*nx+ny: return 2, 1 - 2*(k-nx-ny)/nx
        return 3, 1 - 2*(k-2*nx-ny)/ny
    LF = SF.L
    def ring(s, o, c, kd):  # s in metres of the front slope
        t = s / LF; hx = EX - (EX-RH)*t + SS.s*o; hy = max(EY*(1-t) + SF.s*o, 0.02); out = []
        for k in range(N):
            sd, f = base(k); ds, do = rag[c][k] if kd != "in" else (0,0)
            if kd == "trough": ds, do = ds*0.5, 0
            corner = abs(f) == 1; z = z0 + (z1-z0)*(t + ds/LF) + (SF.c+SS.c)/2*(o+do)
            dx, dy = -ds*(EX-RH)/LF + SS.s*do, -ds*EY/LF + SF.s*do
            near = abs(abs(f)-1) < 2.1/(nx if sd in (0,2) else ny) and not corner; pull = 0.18*(1-t) if corner else 0.0; tuck = 0.04*(1-t) if near else 0.0
            if sd in (0, 2): q = (f*(hx+(dx if corner else 0)) , (hy+dy-tuck)*(-1 if sd == 0 else 1))
            else: q = ((hx+dx-tuck)*(1 if sd == 1 else -1), f*(hy+(dy if corner else 0)))
            out.append(p.v(q[0]-math.copysign(pull, q[0]) if corner else q[0], q[1]-math.copysign(pull, q[1]) if corner else q[1], z))
        return out
    rag = []
    for c in range(nc):
        row, hold = [], 0
        for _ in range(N):
            if hold == 0: hold, val = rng.choice((1,1,2)), (jit(0.04 if c == 0 else 0.028), jit(0.012))
            hold -= 1; row.append(val)
        rag.append(row)
    S5 = section(LF, T, nc); rings = [ring(s, o, c, kd) for s, o, kd, c in S5]; rings.append(ring(LF*0.995, -0.03, 0, "in"))
    def flat(hx, hy, z):
        out = []
        for k in range(N):
            sd, f = base(k); out.append(p.v(*((f*hx, -hy if sd == 0 else hy) if sd in (0,2) else (hx if sd == 1 else -hx, f*hy)), z))
        return out
    inner = [flat(RH*0.8, 0.05, z1-0.62), flat(wx, wy, wz)]
    order = inner + rings; u0 = [rng.uniform(0,4) for _ in range(9)]
    segs = [("field_a", 0.05, 0.75, 8), ("field_a", 0.75, 0.88, 8)] + [(*vseg(S5, k, T), S5[k][3]) for k in range(len(S5))]
    for a in range(len(order)-1):
        b, lo, hi, c = segs[a]
        for k in range(N):
            j = (k+1) % N; sd = base(k)[0]; ax = 0 if sd in (0,2) else 1
            ids = (order[a][k], order[a][j], order[a+1][j], order[a+1][k])
            p.faces.append((ids, tuple((u0[c] + p.verts[i][ax] + sd, band_v(b, v)) for i, v in zip(ids, (lo, lo, hi, hi)))))
    for r in (order[0], order[-1]):
        cos = [p.verts[k] for k in r]
        for t in tessellate_polygon([cos]): p.faces.append((tuple(r[k] for k in t), tuple((cos[k].x, band_v("cut", 0.1)) for k in t)))
    return SF, SS

def bark_ridge(S, half):
    zt = S.z1
    rr = [[(0.10*math.cos(2*math.pi*i/10), y, zt-0.10+0.10*math.sin(2*math.pi*i/10)) for i in range(10)] for y in (-half+.04, 0, half-.04)]
    Part("ridge_roll", TH).loft(rr, lambda k,_i,j: (rr[k][0][1]+8, band_v("field_a", 0.2+0.0628*j)), lambda _e,_i,co: (co.x+1, band_v("cut", 0.16+co.z-zt+.1)))
    n = max(2, round((2*half-0.12)/1.24)); ln = (2*half + 0.12*(n-1))/n; y0 = -half
    for m in range(n):
        rag = [[jit(0.03*JIT) for _ in range(5)] for _ in range(2)]; rings, ys, u0 = [], [], rng.uniform(0,4)
        for k in range(5):
            lift = 0.004 + 0.022*(1-k/4); ys.append(y0 + ln*k/4)
            r = [S(S.L-.46+rag[0][k], 0.045+lift), S(S.L-0.134, 0.065+lift), (0.055, zt+0.038+lift)]
            l = [S(S.L-.46+rag[1][k], 0.045+lift, -1), S(S.L-0.134, 0.065+lift, -1), (-0.055, zt+0.038+lift)]
            top = r + l[::-1]; rings.append([(x, ys[k], z) for x, z in top + [(x*0.985, z-0.045) for x, z in reversed(top)]])
        dn = [0.50,0.14,0.02,0.02,0.14,0.50]*2
        Part("bark", TI).loft(rings, lambda k,i,j,ys=ys,u0=u0: (u0+ys[k], band_v("bark", (0.46 if j==i else 0.5) if i in (5,11) else dn[j%12])),
                              lambda _e,i,co,u0=u0: (u0+co.x, band_v("bark", 0.1+0.04*(i>5))))
        y0 += ln - 0.12
    for sd in (1,-1):
        for d in (0.18, 0.38):
            x, z = S(S.L-d, 0.098, sd); pole("ridge_pole", wobble((x,-half+jit(.05),z),(x,half+jit(.05),z),5,0.012),0.03,5)
    m = max(2, round(2*half/1.2))
    for k in range(m):
        y = -half+0.5 + (2*half-1.0)*k/(m-1); prof = [(S.L-.56,-.03),(S.L-.405,.122),(S.L-.165,.126)]
        pts = [S(s,o) for s,o in prof] + [(0, zt+0.072)] + [S(s,o,-1) for s,o in reversed(prof)]
        rope("ridge_tie", [(x,y,z) for x,z in pts], [(S.s if x>.01 else -S.s if x<-.01 else 0,0,S.c) for x,_ in pts], 0.055, 0.022)

# --- walls: each wall as (start, end, outward normal), counter-clockwise from the front; doors = {wall: [centre along it]}
C = [(-HX,-HY),(HX,-HY),(HX,HY),(-HX,HY)]
if kind == "corner": C[1:2] = [(BX,-HY),(BX,BY),(HX,BY)]
W = [(p, q, ((q[1]-p[1])/math.dist(p,q), (p[0]-q[0])/math.dist(p,q))) for p, q in zip(C, C[1:]+C[:1])]
def at(w, t, out=0.0): a, b, n = (Vector((*q,0)) for q in W[w]); return a + (b-a).normalized()*t + n*out
def wlen(w): return math.dist(W[w][0], W[w][1])
def wall_boards(doors, bands=range(WALL_BANDS)):
    loop, edge, last = [], [], 0.0
    for w in range(len(W)):
        a, b, nrm = (Vector((*q, 0)) for q in W[w]); d = (b-a).normalized(); stops = [0.0]
        for c in doors.get(w, []): stops += [c-0.5, c+0.5]
        stops.append(wlen(w))
        for r in range(0, len(stops), 2):
            s0, s1 = stops[r], stops[r+1]; cnt = round((s1-s0)/0.205); ws = [rng.uniform(.8,1.2) for _ in range(cnt)]; ws = [q*(s1-s0)/sum(ws) for q in ws]; t = s0
            for i, wd in enumerate(ws):
                back = 0.0 if i in (0, cnt-1) else rng.choice([q/1000 for q in range(0,23,2) if abs(q/1000-last) >= .008]); last = back
                loop += [a+d*t-nrm*back, a+d*(t+wd)-nrm*back]; bd = "board%d" % rng.choice(list(bands)); edge += [(bd,0,wd),(bd,0,.02)]; t += wd
            if r+2 < len(stops): loop += [a+d*s1-nrm*.10, a+d*(s1+1.0)-nrm*.10]; edge += [("soot",0,.05)]*2
    keep = [i for i,q in enumerate(loop) if (q-loop[(i+1)%len(loop)]).length > 1e-6]; loop, edge = [loop[i] for i in keep], [edge[i] for i in keep]
    us = [rng.uniform(0,4) for _ in loop]; rings = [[(q.x,q.y,z) for q in loop] for z in (-.10,2.60)]
    Part("boards", TI).loft(rings, lambda k,i,j: (us[i]+rings[k][0][2], band_v(edge[i][0], edge[i][1 if j==i else 2])), lambda _e,_i,co: (co.x, band_v("soot",.05)))

def timbers(posts, doors, heights):
    """posts = {wall: distances along it, corners left out}; battens stop at door posts below the lintel"""
    ropes = Part("lashings", TI)
    for w in range(len(W)):
        n0, n1 = Vector(W[w-1][2]), Vector(W[w][2])
        if n0.x*n1.y - n0.y*n1.x > 0:  # outward corners only
            x, y = Vector(W[w][0]) - (n0+n1)*.05
            pole("post", [(x,y,-.1),(x+jit(.012),y+jit(.012),1.2),(x,y,2.6)], .08, 8, .1)
    for w in range(len(W)):
        L = wlen(w); ds = doors.get(w, []); n = W[w][2]
        for t in posts[w] + [c+s for c in ds for s in (-.57,.57)]:
            dr = any(abs(abs(t-c)-.57) < .01 for c in ds); q = at(w, t, -.035 if dr else -.05)
            pole("post", [(q.x,q.y,-.1),(q.x+jit(.012),q.y+jit(.012),1.2),(q.x,q.y,2.6)], .075 if dr else .065, 8, .1)
        for z in heights[w]:
            spans = [(-.05, L+.05)]
            if z < 1.9:
                for c in ds: a, b = spans.pop(); spans += [(a, c-.52), (c+.52, b)]
            for a, b in spans: pole("batten", wobble((*at(w,a,.03).xy,z),(*at(w,b,.03).xy,z),max(3,round((b-a)/1.4)),.010), .03, 5)
            for t in ([.05, L-.05] if abs(n[0]) > .5 else []) + posts[w] + [c+s for c in ds for s in (-.57,.57)]:
                q = at(w, t, .03)
                if abs(n[1]) > .5: lash(ropes, q.x, z, "x", q.y)
                else: lash(ropes, q.y, z, "y", q.x)

TURN = {(0,-1): 0, (1,0): 1, (0,1): 2, (-1,0): 3}  # quarter turns from facing the front
def facing(w): return TURN[tuple(round(q) for q in W[w][2])]
def put_door(w, t):  # door() stands at x 0 on y -2.5
    q = at(w, t, -2.5); shift(door, q.x, q.y, 0, facing(w))
def put_window(w, t, half=0.25):
    def win():
        z, h = 1.55, .20
        r = [[(x,-half,z-h),(x,half,z-h),(x,half,z+h),(x,-half,z+h)] for x in (-.05,.012)]
        Part("window_dark", TI).loft(r, lambda k,_i,j: (j*.1, band_v("soot",.1)), lambda _e,_i,co: (co.y, band_v("soot",.1)))
        for dz in (h,-h): pole("window_frame", [(.03,-half-.06,z+dz),(.03,half+.06,z+dz)], .025, 6)
        for dy in (half,-half): pole("window_frame", [(.035,dy,z-h-.05),(.035,dy,z+h+.05)], .025, 6)
        n = round(half*2/.085)
        for k in range(n-1): a = -half+2*half*(k+1)/n+jit(.008); pole("window_stick", [(.025,a,z-h),(.025,a+jit(.01),z+h)], .015, 5)
    q = at(w, t); shift(win, q.x, q.y, 0, (facing(w)-1) % 4)
def floor_logs(w, t0, t1):
    """cut ends of the floor logs at the wall's foot"""
    a, b, n = (Vector((*q,0)) for q in W[w]); d = (b-a).normalized(); k = round((t1-t0)/.15)
    for i in range(k):
        q = a + d*(t0+(t1-t0)*(i+.5)/k+jit(.012)); r = rng.uniform(.048,.062)
        pole("floor_log", [q - n*.05 + Vector((0,0,.15)), q + n*(.055+jit(.015)) + Vector((0,0,.15))], r, 7)

def gable_end(S, gy, hw, T, tiers, ends, smoke, ver):
    """both ends; ridge along y, gable grass face at gy"""
    ex = lambda z: max(S.E - (z - S.z0)*S.E/(S.z1-S.z0) - (T-.05)/S.s, 0.0)
    for sy in (-1,1):
        for z0, z1, off, rough in tiers:
            xb, xt, m = min(ex(z0), hw), ex(z1), 14
            out = [(-xb+2*xb*k/m, z0+(jit(rough) if 0<k<m else 0)) for k in range(m+1)] + ([(xt,z1),(-xt,z1)] if xt > .02 else [(0,z1)])
            rings, u0 = [[(x, sy*y, z) for x,z in out] for y in (gy-.2, gy+off)], rng.uniform(0,4)
            Part("gable_grass", TH).loft(rings, lambda k,i,j,o=out,u0=u0: (u0+o[j%len(o)][0], band_v("gable",1.18+.17*k)), lambda _e,_i,co,z1=z1,u0=u0: (u0+co.x, band_v("gable", z1-co.z+.1)))
        pole("tie_pole", wobble((-hw+.15,sy*(gy+.03),2.58),(hw-.15,sy*(gy+.03),2.58),4,.010), .055, 7)
        for z in [q[0]-.02 for q in tiers[1:]]: pole("gable_batten", wobble((-ex(z)*.93,sy*(gy+.03),z),(ex(z)*.93,sy*(gy+.03),z),3,.01), .028, 5)
        if smoke:
            tri = [(-.25,smoke),(.25,smoke),(0,smoke+.30)]
            Part("smoke_dark", TI).loft([[(x,sy*y,z) for x,z in tri] for y in (gy-.05,gy+.012)], lambda k,_i,j: (j*.1,band_v("soot",.1)), lambda _e,_i,co: (co.x,band_v("soot",.1)))
            for (xa,za),(xb,zb) in zip(tri,tri[1:]+tri[:1]): pole("smoke_frame", [(xa*1.15,sy*(gy+.025),za),(xb*1.15,sy*(gy+.025),zb)], .02, 5)
            for x in (-.07,.08): pole("smoke_stick", [(x,sy*(gy+.02),smoke),(x*.8,sy*(gy+.02),smoke+.21)], .015, 5)
        for x, z, r, y in ends: pole("timber_end", [(x,sy*(gy-.1),z),(x,sy*(y+jit(.02)),z)], r, 8)
        for sx in (1,-1):
            pole("verge", wobble((sx*(hw-.03),sy*ver[0],2.55),(sx*.05,sy*ver[1],S.z1-T/S.c*.95-.05),4,.008), .045, 6)
def rafters(S, T, n, hl, wall, sides=(1,-1), add=0):
    """Pole tips against the eave's underside, from inside the wall top to just short of the eave; `add` moves them out along x."""
    ex, ez = S(0, -T)
    for sx in sides:
        for k in range(n):
            y = -hl + 2*hl*k/(n-1) + jit(.06); f = .74+jit(.05)
            pole("rafter", [(sx*(wall-.12+add), y, 2.535), (sx*(wall+(ex-wall)*f+add), y, 2.56+(ez-2.56)*f-.022)], .035, 6)
def pad(hx, hy):
    p = Part("earth", TI); cs, ids = [(1,-1),(1,1),(-1,1),(-1,-1)], []
    for a, b in zip(cs, cs[1:]+cs[:1]):
        for k in range(4):
            cx, cy = a[0]+(b[0]-a[0])*k/4, a[1]+(b[1]-a[1])*k/4; j = jit(.04) if k else 0
            x, y = cx*(hx+.3+j), cy*(hy+.3+j); ids.append([p.v(cx*(hx-.05),cy*(hy-.05),.05),p.v(x,y,-.02),p.v(x,y,-.11),p.v(cx*(hx-.05),cy*(hy-.05),-.11)])
    for k in range(len(ids)):
        for i in range(4):
            a, b = ids[k], ids[(k+1)%len(ids)]; p.faces.append(((a[i],a[(i+1)%4],b[(i+1)%4],b[i]), tuple(((k+q)*1.4,band_v("earth",(0,.328)[w])) for q,w in ((0,0),(0,1),(1,1),(1,0)))))
def trodden(x0, x1, y0, y1, top=.03):
    """An earth floor under an open roof, in strips as wide as the earth band."""
    n = max(1, round((x1-x0)/.33)); w = (x1-x0)/n
    for k in range(n):
        a, u0 = x0+w*k, rng.uniform(0,4); r = [[(a,y,-.11),(a+w,y,-.11),(a+w,y,top),(a,y,top)] for y in (y0,(y0+y1)/2+jit(.1),y1)]
        Part("earth", TI).loft(r, lambda q,_i,j,r=r,u0=u0: (u0+r[q][0][1], band_v("earth",(0,.32,.0,.32,.3)[j] if j in (0,1) else (.32,.0)[j%2])), lambda _e,_i,co: (co.x, band_v("earth",.1)))
def tuft_row(pts):
    p = Part("tufts", TH)
    for root, out in pts:
        for _ in range(3):
            r = Vector(root)+Vector((jit(.04),jit(.04),jit(.03))); d = Vector((out[0]*.85+jit(.2),out[1]*.85+jit(.2),-.53)).normalized()*rng.uniform(.04,.07); a, b = frame(d)
            ids = [p.v(*(r-d*.5+(a*math.cos(t)+b*math.sin(t))*.011)) for t in (0,2.1,4.2)]+[p.v(*(r+d))]
            for f in ((0,1,3),(1,2,3),(2,0,3),(0,2,1)): p.faces.append((tuple(ids[i] for i in f), tuple((.011*q, band_v("field_a",.7 if c<3 else .6)) for q,c in enumerate(f))))
def bind(part, y, z, x):
    """lash() for a post with no wall behind it, seen from +x: the lower ends go into the post, not past it."""
    for m in (1, -1):
        rope("yard_lash", [(x+o,y+m*a,z+b) for a, b, o in ((-.040,-.075,-.075),(-.034,-.030,.024),(.032,.026,.026),(.085,.055,-.080))], [(.8,-m*.5,0),(1,0,0),(1,0,0),(.8,m*.5,0)], .04, .014, part)
def cords(x, y, z, lens, step=.13):
    """Knotted cords on a bar, over smoke-blackened planks: hemp on bare boards can't be read from the street."""
    for k in range(5):
        z0 = z-1.06+.24*k; rg = [[(q,-.012,z0),(q,-.012,z0+.21),(q,.01,z0+.21),(q,.01,z0)] for q in (x-.16+jit(.05), x+step*(len(lens)-1)+.16+jit(.05))]; u0 = rng.uniform(0,4)
        Part("cord_plank", TI).loft(rg, lambda i,e,j,rg=rg,u0=u0: (u0+rg[i][0][0], band_v("soot",(0,.14,.13,0,.01)[j])), lambda _e,_i,co: (co.y, band_v("soot",.05)))
    pole("cord_bar", [(x-.10,y-.02,z),(x+step*(len(lens)-1)+.10,y-.02,z)], .022, 6)
    for q in (0, .5, 1): pole("peg", [(x+step*(len(lens)-1)*q,.03,z), (x+step*(len(lens)-1)*q,y-.05,z+.004)], .016, 5)
    for i, L in enumerate(lens):
        px = x+step*i
        rope("cord", [(px,y-.034,z+.02),(px+jit(.01),y-.05,z-L/2),(px+jit(.015),y-.045,z-L)], [(0,-1,0)]*3, .040, .024)
        for k in range(int((L-.10)/.125)): knot(px+jit(.005), y-.056, z-.11-.125*k)
def knot(x, y, z, r=.041):
    """A lump of rope: a squashed ball, turned a little each time."""
    turn, u0 = rng.uniform(0,2), rng.uniform(0,4)
    rg = [[(x+r*q*math.cos(turn+math.tau*k/6), y+r*q*.8*math.sin(turn+math.tau*k/6), z+dz+.008*math.sin(turn+math.tau*k/6)) for k in range(6)] for dz, q in ((.036,.45),(.014,1.0),(-.014,.96),(-.036,.42))]
    Part("knot", TI).loft(rg, lambda q,_i,k: (u0+.04*k, band_v("rope",.02+.024*q)), lambda _e,k,_co: (u0+.01*(k%2), band_v("rope",.02+.004*k)))
def mat_roll(x0, x1, y, z):
    straw_roll("mat_roll", [(x0+(x1-x0)*k/3,y,z) for k in range(4)], .075, 8)
    for x in (x0+.18, x1-.18):
        t = [2*math.pi*k/8 for k in range(9)]; rope("mat_tie", [(x,y+.077*math.cos(a),z+.077*math.sin(a)) for a in t], [(0,math.cos(a),math.sin(a)) for a in t], .03, .012)
def hang(x, y, z0, z1): rope("mat_cord", [(x,y-.079,z0),(x,y-.05,z0+.10),(x,y,z1)], [(0,-1,0)]*3, .03, .014)
def grass_panel(x0, x1, y0, y1, z0, z1, along):
    n = max(2, round((x1-x0 if along == "x" else y1-y0)/.3)); rings = []
    for z in (z0, z1):
        if along == "x": rings.append([(x0+(x1-x0)*k/n, y0+rng.uniform(0,.02), z) for k in range(n+1)] + [(x1-(x1-x0)*k/n, y1-rng.uniform(0,.02), z) for k in range(n+1)])
        else: rings.append([(x1-rng.uniform(0,.02), y0+(y1-y0)*k/n, z) for k in range(n+1)] + [(x0+rng.uniform(0,.02), y1-(y1-y0)*k/n, z) for k in range(n+1)])
    acc = [0]
    for a, b in zip(rings[0], rings[0][1:]+rings[0][:1]): acc.append(acc[-1]+(Vector(b)-Vector(a)).length)
    Part("grass_panel", TH).loft(rings, lambda k,_i,j: (acc[j], band_v("gable", 0.0 if k else z1-z0)), lambda _e,_i,co: (co.x, band_v("gable",.6+.1*co.y)))

def basket(x, y, r=.18, h=.30, tie=True):
    ring = lambda q, z: [(x+q*math.cos(math.pi*k/6), y+q*math.sin(math.pi*k/6), z) for k in range(12)]; u0 = rng.uniform(0,4)
    p = Part("basket", TH); p.loft([ring(r*.86,0),ring(r,h*.6),ring(r*.97,h),ring(r*.86,h),ring(r*.84,h-.05)], lambda k,_i,j: (u0+j*.1, band_v("side",(0,.18,.30,.33,.36)[k])), lambda _e,_i,co: (u0+co.x, band_v("cut",.16+co.y-y)))
    if tie: t = ring(r*1.0,h*.6); rope("basket_tie", t+t[:1], [(q[0]-x,q[1]-y,0) for q in t+t[:1]], .035, .012)

def build_corner():
    SF, SS = hip_thatch(HX+OV, HY+OV, 1.2, EAVE, TOP, T, 5, HX, HY, 2.56)
    shift(lambda: bark_ridge(SF, 1.32), turn=1)
    dr = {2: [1.0]}                                 # the only door, in the back wall of the open corner
    ps = {0: [1.40, 3.00], 1: [], 2: [], 3: [1.65], 4: [1.4, 2.8, 4.2, 5.6], 5: [1.375, 2.75, 4.125]}
    hs = (.50,1.20,1.90)
    wall_boards(dr); timbers(ps, dr, {0:(.56,1.26,1.96),1:(.50,1.20,2.02),2:(.56,1.26,1.96),3:hs,4:(.56,1.26,1.96),5:hs}); put_door(2, 1.0)
    put_window(0, 2.20, .45); put_window(3, .85, .25); put_window(4, 4.90, .25)
    floor_logs(3, 1.9, 3.2); pad(HX, HY)
    for add, n, S, hl, tn in ((0, 7, SF, HX-.2, 1), (1.2, 5, SS, HY-.2, 0)):
        shift(lambda: rafters(S, T, n, hl, (HY if tn else HX)-add, add=add), turn=tn)
    tuft_row([((rng.uniform(-3.6,3.6), s*(HY+OV), EAVE-.02),(0,s)) for s in (1,-1) for _ in range(12)] + [((s*(HX+OV), rng.uniform(-2.8,2.8), EAVE-.02),(s,0)) for s in (1,-1) for _ in range(8)])
    # --- the open corner: one post, two beams resting on it, joists and reed matting overhead
    px, py = HX-.12, -HY+.12
    pole("corner_post", [(px+.02,py,-.1),(px-.03,py+.02,.8),(px+.015,py-.01,1.7),(px,py,2.40)], .125, 10, .14)
    for dx, dy in ((-.13,.0),(0,.13)): pole("fork", [(px,py,2.18),(px+dx*1.5,py+dy*1.5,2.50)], .06, 7)
    pole("corner_beam", wobble((BX-.15,py-.02,2.48),(HX+.22,py-.02,2.48),3,.012), .085, 8)
    pole("corner_beam", wobble((HX-.10,BY+.15,2.475),(HX-.10,-HY-.20,2.475),3,.012), .08, 8)
    for k in range(5): x = BX+.25+.48*k; pole("joist", [(x,BY+.1,2.53),(x+jit(.03),-HY+.03,2.53)], .035, 6)
    ya, ym, yb, n, u0 = -HY-.09, (BY-HY)/2, BY+.05, 7, rng.uniform(0,4)  # reeds in two lengths; the edges run on into the thatch
    rg = [[(x,ya,2.555+dz),(x,ym,2.55+dz),(x,yb,2.555+dz),(x,yb,2.60),(x,ya,2.60)] for x, dz in ((BX-.02+(HX+.07-BX)*k/n, rng.uniform(0,.010)) for k in range(n+1))]
    vs = ((0,ym-ya),(0,yb-ym),(0,.04),(1.3,0),(0,.04))
    Part("reeds", TH).loft(rg, lambda k,i,j: (u0+rg[k][0][0]+i, band_v("gable", vs[i][j > i])), lambda _e,_i,co: (co.y, band_v("cut",.1+co.z-2.55)))
    trodden(BX-.05, HX-.04, -HY+.04, BY+.04)
    y = BY-.70                                      # floor of split logs on rice husk: the seat people wait on
    for k in range(5):
        a, b, u0 = y+.14*k+.004, y+.14*(k+1)-.004, rng.uniform(0,4); r = [[(x,q,z) for q, z in ((a,-.05),(b,-.05),(b,.13),(b-.035,.182),((a+b)/2,.20),(a+.035,.182),(a,.13))] for x in (BX+.02+jit(.01), HX-.04+jit(.04))]
        Part("log_floor", TI).loft(r, lambda q,i,j,r=r,u0=u0: (u0+r[q][0][0], band_v("board%d" % DOOR_BAND, .02*i+(math.dist(r[0][i][1:],r[0][(i+1)%7][1:]) if j > i else 0))), lambda _e,_i,co: (co.y, band_v("end",.02+co.z)))
    shift(lambda: cords(-.72, -.05, 1.78, [.36,.45,.36,.90,.45,.36,1.0,.27,.45,.36,.40,.45]), BX, BY-1.18, 0, 1)
    shift(lambda: basket(BX+.28, BY-.30, tie=False), 0, 0, .185); basket(BX+.25, BY-1.10, tie=False)  # one on the logs, one under the cords

def build_lean():
    S = gable_thatch(HX+OV, EAVE, TOP, HY+.30, HY+.65, T, 5, 36, HX, 2.56)
    bark_ridge(S, HY+.66)
    gable_end(S, HY-.03, HX, T, [(2.57,3.45,0,0),(3.39,4.30,.03,.03),(4.24,4.80,.05,.03)], [(0,4.915,.06,HY+.45),(1.9,3.56,.055,HY+.35),(-1.9,3.56,.055,HY+.35),(HX-.05,2.55,.06,HY+.22),(-HX+.05,2.55,.06,HY+.22)], 4.32, (HY+.18,HY+.50))
    rafters(S, T, 7, HY-.15, HX, sides=(-1,))
    dr = {0: [2.05], 1: [1.0+2.0]}                    # front x -1.20; workers' door in the lean-to wall at y 0 (z 0)
    ps = {0: [3.90, 5.20], 1: [1.2, 4.75], 2: [1.625, 3.25, 4.875], 3: [1.5, 3.0, 4.5]}
    wall_boards(dr); timbers(ps, dr, {0:(.56,1.26,1.96),1:(.50,1.20,1.96),2:(.56,1.26,1.96),3:(.50,1.20,1.90)})
    put_door(0, 2.05); put_door(1, 3.0)
    put_window(0, 4.55, .45); put_window(3, 3.75, .25); put_window(2, 4.06, .25)
    floor_logs(3, .2, 5.8)
    pad(HX, HY)
    tuft_row([((s*(HX+OV), rng.uniform(-3.2,3.2), EAVE-.02),(s,0)) for s in (1,-1) for _ in range(16)])
    # --- the lean-to: x 3.25..5.95, y -1.20..3.20 (Godot z +1.2..-3.2); bark sheets on poles, tucked under the thatch eave
    x0, z0, x1, z1 = HX, 2.60, 5.95, 2.08; y0, y1 = -1.20, 3.20
    d = Vector((x1-x0,0,z1-z0)); L = d.length; d.normalize(); up = Vector((-d.z,0,d.x)); up = up if up.z > 0 else -up
    pt = lambda s,o: Vector((x0,0,z0))+d*s+up*o
    def strip(name, bd, a, b, s0, end, o, t, wide):
        u0, sk = rng.uniform(0,4), [jit(.02), jit(.03), jit(.04)]
        rg = [[(*(lambda v: (v.x, yy, v.z))(pt(q, oo)),) for yy, oo in ((a+k,o-t),(b+k,o-t),(b+k,o),((a+b)/2+k,o+.012),(a+k,o))] for q, k in ((s0,sk[0]),((s0+end)/2,sk[1]),(end,sk[2]))]
        Part(name, TI).loft(rg, lambda q,i,j: (u0+q*(end-s0)/2, band_v(bd,(0,wide,wide-.03,wide/2,.03,0)[j])), lambda _e,i,co: (u0+.02*(i>1), band_v(bd,.05+wide*.6*(i in (1,2)))))
    rows, step = 6, (L+.06)/6                       # bark in six lapped courses, grain down the slope, each lower edge on the next
    for c in range(rows):
        cuts = [y0-.03] + [y0+(y1-y0)*(k+.5*(c % 2))/5+jit(.06) for k in range(1, 5)] + [y1+.03]
        for a, b in zip(cuts, cuts[1:]):
            rg, u0 = [[(v.x, y, v.z) for y, v in ((a,pt(q,o-.035)),(b,pt(q,o-.035)),(b,pt(q,o+jit(e))),(a,pt(q,o+jit(e))))] for q, o, e in ((step*c-.04,.013,0),(step*(c+1)+(jit(.02) if c == rows-1 else 0),.040,.008))], rng.uniform(0,4)
            Part("lean_bark", TI).loft(rg, lambda q,i,j,rg=rg,u0=u0: (u0+rg[q][j%4][1]+.02*(i%2)*(j-i), band_v("bark",.01+.51*q)), lambda e,i,co,u0=u0: (u0+co.y, band_v("bark",.05+.02*(i>1)) if e else band_v("soot",.05)))  # upper edges dark, or they look like daylight from below
    for y in (-.92, -.12, .62, 1.52, 2.38, 2.92): strip("lean_board", "board%d" % DOOR_BAND, y-.12, y+.12+jit(.02), .10+jit(.08), L-.10+jit(.16), .078, .034, .24)
    for y in (-1.05,-.2,.65,1.5,2.35,3.05): a, b = pt(-.05,-.06), pt(L+.02,-.06); pole("lean_rafter", wobble((a.x,y,a.z),(b.x,y,b.z),2,.01), .04, 6)
    for s in (.95, 2.45): a = pt(s,.118); pole("lean_hold", wobble((a.x,y0+.05,a.z),(a.x,y1-.05,a.z),4,.015), .03, 5)
    beam = pt(L-.28,-.155); pole("lean_beam", wobble((beam.x,y0+.02,beam.z),(beam.x,y1-.02,beam.z),3,.01), .06, 7)
    rp = Part("yard_lash", TI)
    for y in (-.95, 1.0, 2.95):
        pole("lean_post", [(beam.x,y,-.1),(beam.x+jit(.015),y+jit(.015),1.0),(beam.x,y,beam.z-.03)], .07, 8, .1); bind(rp, y, beam.z-.02, beam.x+.06)
    grass_panel(HX+.02, beam.x+.03, 2.90, 3.0, -.05, 1.30, "x"); grass_panel(HX+.02, beam.x+.03, 2.92, 3.02, 1.20, 2.12, "x")
    for z in (.7,1.25,1.8): pole("yard_batten", wobble((HX-.03,3.035,z),(beam.x+.1,3.035,z),2,.006), .03, 5)
    # work log being split into boards, along the lean-to's back half; two bearers, two wedges
    for sd in (1,-1):                               # two halves, joined at the far end and 9 cm apart at the near one
        rg = []
        for y, gap in ((1.10,.085),(1.95,.045),(2.80,.004)):
            arc = [math.pi*(q/8-.5) for q in range(9)]; cx = 3.63+sd*gap/2
            rg.append([(cx+sd*.17*math.cos(t), y, .36+.17*math.sin(t)) for t in arc])
        u0 = rng.uniform(0,4)
        Part("work_log", TI).loft(rg, lambda k,i,j,u0=u0: (u0+.85*k, band_v("round",.055*j) if i < 8 else band_v("board%d" % DOOR_BAND,.24*(j==i))), lambda _e,i,co,sd=sd: (.125+(co.x-3.63)*.6, 3.35+(co.z-.36)*.6))
    for y in (1.35,2.55): pole("bearer", [(3.35,y,.10),(4.0,y,.10)], .10, 7)
    for y, w in ((1.28,.075),(1.62,.058)): board("wedge", 3.63-w/2,3.63+w/2, y-.05,y+.05, .40,.62, "z", band=2)
    door = "board%d" % DOOR_BAND
    boat = lambda w, h: [(0,-h), (w,-h*.45), (w,h*.45), (0,h), (-w,h*.45), (-w,-h*.45)]
    for k in range(8):                              # finished wooden hoe blades, each on a peg through its shaft hole; one peg is empty
        y = .98+.235*k; pole("peg", [(HX-.02,y,1.78),(HX+.17,y,1.795)], .015, 5)
        if k == 5: continue
        lo, u0 = 1.42+jit(.012), rng.uniform(0,4)
        Part("hoe", TI).loft([[(x,y+q,z) for q,z in ((-.05,1.89),(.05,1.89),(.08,1.72),(.074,lo),(-.074,lo),(-.08,1.72))] for x in (HX+.065,HX+.092)], lambda q,_i,j,u0=u0: (u0+q*.03+.1*(j%6), band_v(door,.03*q)), lambda _e,_i,co,y=y,u0=u0: (u0+co.z, band_v(door,.12+co.y-y)))
        Part("hoe_collar", TI).loft([[(x,y+a,1.785+b) for a,b in boat(w,h)] for x,w,h in ((HX+.088,.036,.085),(HX+.120,.022,.060))], lambda q,_i,j,u0=u0: (u0+.03*q+.05*(j%6), band_v(door,.03*q+.01)), lambda _e,_i,co,y=y,u0=u0: (u0+co.z, band_v(door,.12+co.y-y)))
    # leaning on the screen: two split boards, and one with three hoes cut in a row and not yet parted (Nishikawazu)
    def leaning(name, x, H, t, cuts):
        si = .24/H; co = math.sqrt(1-si*si); u0 = rng.uniform(0,4); at_h = lambda h, o: ((2.95 if H > 1.3 else 2.915)-si*(H-h)-co*o, -.03+co*h+si*o)
        rg = [[(x-w/2,*at_h(h,0)),(x+w/2,*at_h(h,0)),(x+w/2,*at_h(h,t)),(x-w/2,*at_h(h,t))] for h, w in cuts]
        Part(name, TI).loft(rg, lambda k,i,j: (u0+cuts[k][0], band_v(door,((cuts[k][1],t)[i%2]) if j > i else 0)), lambda _e,_i,c: (u0+c.x, band_v(door,.05+c.y-2.6)))
        return at_h
    leaning("split_board", 4.98, 1.80, .045, ((0,.20),(1.80,.19))); leaning("split_board", 5.24, 1.62, .04, ((0,.17),(1.62,.18)))
    at_h = leaning("hoe_blanks", 4.62, 1.23, .035, ((0,.17),(.385,.17),(.40,.075),(.42,.075),(.435,.17),(.795,.17),(.81,.075),(.83,.075),(.845,.17),(1.23,.17)))
    for h in (.20,.615,1.03):
        Part("blank_collar", TI).loft([[(4.62+a,*at_h(h+b,o)) for a,b in boat(w,l)] for o,w,l in ((.03,.040,.09),(.066,.024,.06))], lambda q,_i,j: (.03*q+.05*(j%6), band_v(door,.03*q+.01)), lambda _e,_i,c: (c.z, band_v(door,.1+c.x-4.62)))


def build_hood():
    def roof():
        S = gable_thatch(HY+OV, EAVE, TOP, HX+.25, HX+.50, T, 5, 38, HY, 2.56); bark_ridge(S, HX+.51)
        gable_end(S, HX-.03, HY, T, [(2.57,3.45,0,0),(3.39,4.30,.03,.03),(4.24,4.80,.05,.03)], [(0,4.90,.06,HX+.35),(1.75,3.58,.055,HX+.28),(-1.75,3.58,.055,HX+.28),(HY-.05,2.55,.06,HX+.18),(-HY+.05,2.55,.06,HX+.18)], 4.32, (HX+.14,HX+.36))
        rafters(S, T, 7, HX-.15, HY)
        tuft_row([((s*(HY+OV), rng.uniform(-3.6,3.6), EAVE-.02),(s,0)) for s in (1,-1) for _ in range(12)])
    shift(roof, turn=1)
    dr = {0: [4.75]}; HC = 1.25
    ps = {0: [1.40, 2.80, 6.05], 1: [1.5,3.0,4.5], 2: [1.4,2.8,4.2,5.6], 3: [1.5,3.0,4.5]}
    wall_boards(dr, bands=(0,1)); timbers(ps, dr, {0:(.56,1.26),1:(.50,1.20,1.90),2:(.56,1.26,1.96),3:(.50,1.20,1.90)}); put_door(0, 4.75)
    put_window(0, 2.10, .45); put_window(3, 2.25, .25); put_window(2, 3.50, .25)
    floor_logs(0, .2, 3.7); pad(HX, HY)
    mat_roll(-2.05, -.75, -(HY+.12), 2.12)
    for x in (-1.87,-.93): hang(x, -(HY+.12), 2.12, 2.60)
    # --- the hood: gable roof of the same thatch, its back end buried in the main eave's face
    def hood():
        E0, E1 = 2.55, 3.38; S = gable_thatch(1.15, E0, E1, .86, .97, .22, 3, 9, .85, 2.48)
        straw_roll("straw_roll", [(0,y,E1+.02) for y in (-.98,-.3,.4,1.02)], .085, 8)
        for y in (-.7,-.15): pts = [S(S.L-.20,.03),S(S.L-.10,.11),(0,E1+.115),S(S.L-.10,.11,-1),S(S.L-.20,.03,-1)]; rope("ridge_tie", [(x,y,z) for x,z in pts], [(x,0,1) for x,_ in pts], .045, .018)
        ex = lambda z: max(1.15-(z-E0)*1.15/(E1-E0)-.17/S.s, 0)
        out = [(-.80,2.48),(.80,2.48),(.80,2.56),(ex(3.04),3.04),(-ex(3.04),3.04),(-.8,2.56)]
        rg = [[(x,y,z) for x,z in out] for y in (-.42,-.55)]
        Part("gable_grass", TH).loft(rg, lambda k,i,j: (out[j%6][0]+2, band_v("gable",.6+.1*k)), lambda _e,_i,co: (co.x+2, band_v("gable",3.2-co.z)))
        pole("hood_tie", wobble((-1.0,-.52,2.46),(1.0,-.52,2.46),3,.008), .05, 7)
        for sx in (1,-1):
            pole("hood_post", [(sx*.78,-.50,-.1),(sx*.78+jit(.01),-.50,1.2),(sx*.78,-.50,2.50)], .07, 8, .1)
            pole("hood_plate", [(sx*.79,-.66,2.41),(sx*.79,.62,2.41)], .088, 8)
            a, b = S(.12,-.21,sx), S(S.L-.08,-.21,sx); pole("verge", [(a[0],-.82,a[1]),(b[0],-.90,b[1])], .032, 6)
            x0, x1 = sorted((sx*.72, sx*.84)); grass_panel(x0, x1, -.46, .62, -.05, 1.30, "y"); x0, x1 = sorted((sx*.73, sx*.85)); grass_panel(x0, x1, -.47, .62, 1.20, 2.37, "y")
            for z in (.55,1.24,1.92): pole("yard_batten", [(sx*.87,-.56,z),(sx*.87,.60,z)], .028, 5)
    shift(hood, HC, -3.62)
    trodden(HC-.72, HC+.72, -4.12, -HY+.02); basket(HC-.50, -3.30)  # the ration


# --- checks
YARD = {"earth", "log_floor", "basket", "basket_tie", "cord", "cord_bar", "cord_plank", "knot", "corner_post", "corner_beam", "fork", "joist", "lean_post", "lean_beam",
        "lean_rafter", "lean_hold", "lean_bark", "lean_board", "work_log", "bearer", "wedge", "peg", "hoe", "hoe_collar", "split_board", "hoe_blanks", "blank_collar", "yard_batten", "yard_lash",
        "grass_panel", "reeds", "mat_roll", "mat_tie", "mat_cord", "hood_tie", "hood_post", "hood_plate"}  # stand outside the wall box on purpose
BOUNDS = {"corner": (4.12, 3.40, 3.40), "lean": (6.12, 3.74, 3.74), "hood": (4.08, 4.66, 3.60)}  # |x|, front, back
HEAD = {"corner": (2.40, [(x, y) for x in (1.2, 2.2, 3.1) for y in (-2.4, -1.6)]),  # the lowest thing above her, and where to look
        "lean": (1.90, [(x, y) for x in (4.2, 5.3, 5.67) for y in (-.6, 1.6)]),
        "hood": (2.40, [(x, y) for x in (.75, 1.25, 1.75) for y in (-3.3, -3.9, -4.14)])}


def collision_top(x, y):
    """Height of the collision roof. The numbers are RoofShape's in scenes/world/city/house_mid_*.tscn, written out on
    purpose: a changed roof here must fail until the scene is changed too."""
    if kind == "corner":
        return 2.85 + 2.6 * min((3.25 - abs(y)) / 3.25, (4.0 - abs(x)) / 2.8)
    return 2.85 + 2.6 * (1 - (abs(x) / 3.75 if kind == "lean" else abs(y) / 3.5))


def outside_walls(c):
    """How far a point stands out of the scenes' wall boxes; the corner house's walls are an L."""
    hx, hy = {"corner": (3.5, 2.75), "lean": (3.25, 3.0), "hood": (3.5, 3.0)}[kind]
    d = max(abs(c.x) - hx, abs(c.y) - hy)
    return max(d, min(c.x - .9, -.55 - c.y)) if kind == "corner" else d


def floating():
    """Names of parts that don't touch, directly or through others, the wall boards."""
    trees = [BVHTree.FromPolygons(p.verts, [f[0] for f in p.faces]) for p in parts]
    boxes = [[(min(v[i] for v in p.verts) - .006, max(v[i] for v in p.verts) + .006) for i in range(3)] for p in parts]
    todo = [k for k, p in enumerate(parts) if p.name == "boards"]
    left = set(range(len(parts))) - set(todo)
    while todo:
        a = todo.pop()
        for b in list(left):
            if any(boxes[a][i][0] > boxes[b][i][1] or boxes[b][i][0] > boxes[a][i][1] for i in range(3)):
                continue
            if trees[a].overlap(trees[b]) or any(trees[a].find_nearest(v, .006)[0] for v in parts[b].verts) or any(trees[b].find_nearest(v, .006)[0] for v in parts[a].verts):
                left.discard(b)
                todo.append(b)
    return [(parts[k].name, tuple(round(q, 2) for q in parts[k].verts[0])) for k in left]


def check_mid(ob, names, bad):
    fails = []

    def ok(name, cond, detail=""):
        print("MID check %s %s %s" % ("ok  " if cond else "FAIL", name, detail))
        if not cond:
            fails.append(name)
    me = ob.data
    count = {n: names.count(n) for n in set(names)}
    print("MID tris", dict(sorted(count.items(), key=lambda q: -q[1])))
    ok("triangles", len(me.polygons) <= 15000, len(me.polygons))
    ok("parts closed and outward", not bad, bad[:6])
    loose = floating()
    ok("no part floats", not loose, loose[:8])
    co = [v.co for v in me.vertices]
    lo, hi = [min(c[i] for c in co) for i in range(3)], [max(c[i] for c in co) for i in range(3)]
    side, front, back = BOUNDS[kind]
    ok("bounds", max(-lo[0], hi[0]) <= side and -lo[1] <= front and hi[1] <= back and lo[2] >= -.12 and hi[2] <= 5.62, [round(q, 2) for q in lo + hi])
    used = {}
    for f, n in zip(me.polygons, names):
        used.setdefault(n, set()).update(f.vertices)
    out = max((outside_walls(co[i]), n) for n, ids in used.items() if n not in YARD for i in ids if .05 < co[i].z < 2.15)
    ok("walls keep to the collision box", out[0] <= .10, "%.3f %s" % out)
    low = min(co[i].z for i in used["thatch"])
    ok("eave height", low >= 2.35, "%.3f" % low)
    tree = BVHTree.FromPolygons(co, [tuple(f.vertices) for f in me.polygons])
    gaps, holes = [], 0
    for ix in range(-14, 15):
        for iy in range(-12, 13):
            x, y = ix * .25, iy * .25
            if abs(x) > HX + .2 or abs(y) > HY + .2:
                continue
            hit, _n, idx, _d = tree.ray_cast(Vector((x, y, 9)), Vector((0, 0, -1)))
            holes += hit is None
            if hit and names[idx] == "thatch":
                gaps.append(abs(hit.z - collision_top(x, y)))
    near = sum(g <= .07 for g in gaps) / len(gaps)
    ok("roof follows the collision", near >= .90 and max(gaps) <= (.15 if kind == "corner" else .12) and not holes,
       "%.0f%% within 7 cm, worst %.3f, holes %d" % (100 * near, max(gaps), holes))
    need, spots = HEAD[kind]
    head = [tree.ray_cast(Vector((x, y, .9)), Vector((0, 0, 1)))[0].z for x, y in spots]
    ok("headroom", min(head) >= need, "lowest %.2f" % min(head))
    uv, over, dens = me.uv_layers[0].data, {}, {}
    for f, n in zip(me.polygons, names):
        q = [uv[i].uv * SHEET for i in f.loop_indices]
        if not any(all(a + .01 <= c.y <= b - .01 for c in q) for a, b in (TH_BANDS if f.material_index == TH else TI_BANDS).values()):
            over[n] = over.get(n, 0) + 1
        if f.area > 1e-3:
            dens.setdefault(n, []).append((f.area, math.sqrt(abs((q[1] - q[0]).cross(q[2] - q[0])) / 2 / f.area)))
    ok("UVs stay in their bands", not over, over)
    for n, d in sorted(dens.items(), key=lambda q: -sum(a for a, _ in q[1])):
        area = sum(a for a, _ in d)
        print("MID density %-13s %5.1f m2, %3.0f%% of it within 15%% of 512 px/m" % (n, area, 100 * sum(a for a, k in d if .85 <= k <= 1.15) / area))
    return fails


def main_mid():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    {"corner": build_corner, "lean": build_lean, "hood": build_hood}[kind]()
    ob, names, bad = to_mesh()
    ob.name = ob.data.name = "SM_city_house_mid_" + kind
    fails = check_mid(ob, names, bad)
    os.makedirs(CACHE, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(CACHE, "house_%s.blend" % kind))
    if fails:
        sys.exit("MID checks failed: %s" % fails)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True,
                              export_animations=False, export_yup=True, export_tangents=True)
    print("MID wrote", OUT)


if __name__ == "__main__":
    main_mid()
