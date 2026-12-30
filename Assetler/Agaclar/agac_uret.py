# SonMakas — prosedurel agac uretici (Blender gerektirmez, yalnizca numpy)
# Kullanim: python agac_uret.py <cikis_klasoru>
# Stil: Assetler stil rehberi — dokusuz duz renkli PBR, roughness 0.9, metre, Y-up GLB,
#       pivot taban ortasi, tek node / tek mesh, ton cesitliligi icin varyant malzemeler.
import numpy as np, json, struct, sys, os, math

# ---------------- malzemeler (linear RGB, metallic 0) ----------------
MATS = {
 'Kabuk_Koyu':     (0.085,0.055,0.036),
 'Kabuk_Kizil':    (0.250,0.105,0.055),
 'Kabuk_Gri':      (0.190,0.175,0.140),
 'Kabuk_Acik':     (0.360,0.340,0.280),
 'Kabuk_Palmiye':  (0.260,0.190,0.120),
 'Igne_Koyu':      (0.030,0.070,0.042),
 'Igne_Orta':      (0.048,0.100,0.055),
 'Igne_Acik':      (0.075,0.135,0.065),
 'Yaprak_Yesil1':  (0.085,0.150,0.050),
 'Yaprak_Yesil2':  (0.060,0.120,0.045),
 'Yaprak_Sari':    (0.150,0.200,0.065),
 'Zeytin_Gumus1':  (0.170,0.200,0.130),
 'Zeytin_Gumus2':  (0.130,0.160,0.100),
 'Palmiye_Yaprak1':(0.080,0.165,0.055),
 'Palmiye_Yaprak2':(0.110,0.190,0.060),
 'Palmiye_Kuru':   (0.330,0.230,0.095),
 'Hurma':          (0.400,0.200,0.050),
 'Sedir_Mavi1':    (0.050,0.100,0.085),
 'Sedir_Mavi2':    (0.070,0.125,0.100),
 'Ardic_Koyu':     (0.040,0.075,0.060),
 'Ardic_Mavi':     (0.065,0.105,0.085),
}
DOUBLE = {'Palmiye_Yaprak1','Palmiye_Yaprak2','Palmiye_Kuru'}

class Builder:
    def __init__(s): s.parts = {}
    def add(s, mat, V, F, N=None):
        V = np.asarray(V, float); F = np.asarray(F, np.int64)
        if N is None: N = smooth_normals(V, F)
        s.parts.setdefault(mat, []).append((V, N, F))
    def merged(s):
        out = {}
        for m, lst in s.parts.items():
            vs, ns, fs, o = [], [], [], 0
            for V, N, F in lst:
                vs.append(V); ns.append(N); fs.append(F + o); o += len(V)
            out[m] = (np.vstack(vs), np.vstack(ns), np.vstack(fs))
        return out
    def tris(s): return sum(len(F) for l in s.parts.values() for _,_,F in l)

def smooth_normals(V, F):
    N = np.zeros_like(V)
    fn = np.cross(V[F[:,1]]-V[F[:,0]], V[F[:,2]]-V[F[:,0]])
    for k in range(3): np.add.at(N, F[:,k], fn)
    l = np.linalg.norm(N, axis=1, keepdims=True); l[l==0] = 1
    return N / l

# ---------------- primitifler (Z-yukari, metre) ----------------
def _frames(P):
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    up = np.array([1.0,0,0]) if abs(T[0][2]) > 0.9 else np.array([0,0,1.0])
    Nn = np.cross(T[0], up); Nn /= np.linalg.norm(Nn)
    Ns = [Nn]
    for i in range(1, len(P)):
        n = Ns[-1] - np.dot(Ns[-1], T[i]) * T[i]; n /= np.linalg.norm(n); Ns.append(n)
    Ns = np.array(Ns); Bs = np.cross(T, Ns)
    return T, Ns, Bs

def tube(b, mat, P, R, seg=8, cap=True, rings=None, rng=None, rough=0.0):
    """P: (n,3) yol, R: (n,) yaricap. rings: halka kabartma (palmiye). rough: kabuk duzensizligi"""
    P = np.asarray(P, float); R = np.asarray(R, float)
    T, Nn, Bn = _frames(P)
    th = np.linspace(0, 2*np.pi, seg, endpoint=False)
    V = []
    for i in range(len(P)):
        r = R[i]
        if rings: r = r * (1 + rings * (0.5 + 0.5*np.cos(i*np.pi)))
        rr = r * (1 + (rough * rng.uniform(-1,1,seg) if rough else 0))
        ring = P[i] + (np.outer(np.cos(th)*rr, Nn[i]) + np.outer(np.sin(th)*rr, Bn[i]))
        V.append(ring)
    V = np.vstack(V); F = []
    n = len(P)
    for i in range(n-1):
        for j in range(seg):
            a = i*seg+j; c = i*seg+(j+1)%seg; d = (i+1)*seg+j; e = (i+1)*seg+(j+1)%seg
            F += [[a,c,e],[a,e,d]]
    if cap:
        tip = len(V); V = np.vstack([V, P[-1] + T[-1]*R[-1]*0.6])
        for j in range(seg): F.append([(n-1)*seg+j, (n-1)*seg+(j+1)%seg, tip])
    b.add(mat, V, F)

def bezier(p0, p1, p2, n):
    t = np.linspace(0,1,n)[:,None]
    return (1-t)**2*p0 + 2*(1-t)*t*p1 + t**2*p2

_ICO = {}
def icosphere(sub):
    if sub in _ICO: return _ICO[sub]
    t = (1+5**0.5)/2
    V = [[-1,t,0],[1,t,0],[-1,-t,0],[1,-t,0],[0,-1,t],[0,1,t],[0,-1,-t],[0,1,-t],[t,0,-1],[t,0,1],[-t,0,-1],[-t,0,1]]
    F = [[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],
         [3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]]
    V = [np.array(v,float)/np.linalg.norm(v) for v in V]
    for _ in range(sub):
        cache = {}; NF = []
        def mid(a,b_):
            k = (min(a,b_),max(a,b_))
            if k not in cache:
                m = V[a]+V[b_]; V.append(m/np.linalg.norm(m)); cache[k] = len(V)-1
            return cache[k]
        for a,b_,c in F:
            ab,bc,ca = mid(a,b_),mid(b_,c),mid(c,a)
            NF += [[a,ab,ca],[b_,bc,ab],[c,ca,bc],[ab,bc,ca]]
        F = NF
    _ICO[sub] = (np.array(V), np.array(F)); return _ICO[sub]

def blob(b, mat, c, r, rng, scale=(1,1,1), sub=2, bump=0.18, flat_bottom=0.0):
    V, F = icosphere(sub); V = V.copy()
    # puruzlu yaprak kumesi: birkac rastgele sinus dalgasi
    d = np.ones(len(V))
    for _ in range(4):
        k = rng.normal(size=3); k /= np.linalg.norm(k)
        d += bump/2 * np.sin(V @ k * rng.uniform(3,6) + rng.uniform(0,6.28))
    V = V * d[:,None]
    if flat_bottom:  # alt yuzeyi duzlestir (stilize bulut-agac gorunumu)
        z = V[:,2]; V[:,2] = np.where(z < -flat_bottom, -flat_bottom + (z+flat_bottom)*0.35, z)
    V = V * np.array(scale) * r + np.array(c)
    b.add(mat, V, F)

def tier(b, mat, c, r, h, rng, seg=16, lobes=7, wav=0.14, droop=0.25, under=0.35):
    """Konik igne katmani: tepe + dalgali kenar + ic alt yuzey."""
    cx, cy, cz = c
    th = np.linspace(0, 2*np.pi, seg, endpoint=False) + rng.uniform(0, 6.28)
    rr = r * (1 + wav*np.sin(lobes*th + rng.uniform(0,6.28)) + rng.uniform(-0.05,0.05,seg))
    rimz = cz - droop*h*(0.5+0.5*np.sin(lobes*th))
    rim = np.stack([cx+np.cos(th)*rr, cy+np.sin(th)*rr, rimz], 1)
    mid = np.stack([cx+np.cos(th)*rr*0.55, cy+np.sin(th)*rr*0.55, np.full(seg, cz+h*0.5)], 1)
    top = np.array([[cx+rng.uniform(-.05,.05)*r, cy+rng.uniform(-.05,.05)*r, cz+h]])
    V = np.vstack([rim, mid, top]); F = []
    for j in range(seg):
        k = (j+1)%seg
        F += [[j,k,seg+k],[j,seg+k,seg+j],[seg+j,seg+k,2*seg]]
    b.add(mat, V, F)
    # alt yuzey (ayri vertexler -> kenarda keskin hat)
    inner = np.stack([cx+np.cos(th)*rr*0.35, cy+np.sin(th)*rr*0.35, np.full(seg, cz+h*under*0.6)], 1)
    V2 = np.vstack([rim, inner, [[cx,cy,cz+h*under]]]); F2 = []
    for j in range(seg):
        k = (j+1)%seg
        F2 += [[j,seg+k,k],[j,seg+j,seg+k],[seg+j,2*seg,seg+k]]
    b.add(mat, V2, F2)

def frond(b, mat, base, yaw, pitch, L, W, rng, n=10, droop=1.0, fold=0.35, leaflets=True):
    """Palmiye yapragi: V kesitli, sarkan serit + kenarda testere disli yapraklar. Cift yuzlu."""
    d = np.array([math.cos(yaw)*math.cos(pitch), math.sin(yaw)*math.cos(pitch), math.sin(pitch)])
    side = np.array([-math.sin(yaw), math.cos(yaw), 0.0])
    V = []
    for i in range(n+1):
        t = i/n
        p = np.array(base) + d*L*t + np.array([0,0,-droop*L*t*t*0.9])
        w = W * math.sin(math.pi*min(1, t*1.15+0.05))**0.8
        up = np.array([0,0,1.0])*w*fold
        V += [p - side*w + up*0.0 - up*0.3, p + np.array([0,0,0.02]) + up*0.5, p + side*w - up*0.3]
        if leaflets:  # disli kenar
            V[-3] = V[-3] - side*w*0.25*(i%2) ; V[-1] = V[-1] + side*w*0.25*(i%2)
    V = np.array(V); F = []
    for i in range(n):
        a = i*3
        F += [[a,a+3,a+4],[a,a+4,a+1],[a+1,a+4,a+5],[a+1,a+5,a+2]]
    F = np.array(F)
    b.add(mat, V, F)
    b.add(mat, V.copy(), F[:, ::-1])        # arka yuz
    # sap
    tube(b, 'Kabuk_Palmiye', bezier(np.array(base), np.array(base)+d*L*0.15, np.array(base)+d*L*0.3+np.array([0,0,-droop*L*0.05]), 3),
         [W*0.12, W*0.09, W*0.06], seg=5, cap=False)

# ---------------- agaclar ----------------
def trunk_path(h, lean, rng, n=8, base=-0.15):
    p0 = np.array([0,0,base]); p2 = np.array([lean[0], lean[1], h])
    p1 = (p0+p2)/2 + np.array([rng.uniform(-1,1)*h*0.04, rng.uniform(-1,1)*h*0.04, 0])
    return bezier(p0, p1, p2, n)

def roots(b, mat, r, rng, k=5):
    """Kisa, kalin kok cikintilari (govde tabanini zemine oturtur)."""
    for i in range(k):
        a = i/k*2*np.pi + rng.uniform(-.3,.3)
        d = np.array([math.cos(a), math.sin(a), 0])
        P = bezier(np.array([0,0,r*1.6]), d*r*0.8+np.array([0,0,0.12]), d*r*1.9+np.array([0,0,-0.12]), 4)
        tube(b, mat, P, np.linspace(r*0.62, r*0.22, 4), seg=6, cap=True)

def agac_karacam(rng):
    b = Builder(); H = 13.0
    P = trunk_path(H*0.9, (0.4,0.15), rng)
    tube(b, 'Kabuk_Kizil', P, np.linspace(0.34, 0.07, len(P)), seg=10, rng=rng, rough=0.04)
    roots(b, 'Kabuk_Kizil', 0.32, rng)
    mats = ['Igne_Koyu','Igne_Orta','Igne_Acik']
    n = 11
    for i in range(n):  # spiral dallar, uclarinda yassi igne kumeleri
        t = i/(n-1); z = 5.2 + t*(H-6.6)
        c = P[np.argmin(abs(P[:,2]-z))]
        a = i*2.4 + rng.uniform(-.3,.3); d = np.array([math.cos(a), math.sin(a), 0])
        reach = 2.6*(1-t)**0.7 + 0.5
        e = c + d*reach + np.array([0,0,0.5])
        tube(b, 'Kabuk_Kizil', bezier(c, c+d*reach*0.5+np.array([0,0,0.2]), e, 4), np.linspace(0.12,0.04,4), seg=6)
        blob(b, mats[i%3], e+np.array([0,0,0.15]), 1.25-0.45*t, rng, scale=(1.45,1.45,0.6), flat_bottom=0.35, bump=0.22)
    blob(b, 'Igne_Acik', P[-1]+np.array([0,0,0.2]), 0.9, rng, scale=(1.2,1.2,0.8), flat_bottom=0.3)
    return b, 'Karacam — her yerde gorulebilen, bos govde + kumeli igne tacı'

def agac_mese(rng):
    b = Builder(); H = 9.0
    P = trunk_path(3.2, (0.1,0), rng, n=5)
    tube(b, 'Kabuk_Koyu', P, np.linspace(0.45, 0.33, len(P)), seg=10, rng=rng, rough=0.06)
    roots(b, 'Kabuk_Koyu', 0.42, rng, k=6)
    mats = ['Yaprak_Yesil1','Yaprak_Yesil2','Yaprak_Sari']
    ends = []
    for i in range(4):
        a = i/4*2*np.pi + rng.uniform(-.4,.4)
        d = np.array([math.cos(a), math.sin(a), 0])
        e = P[-1] + d*rng.uniform(2.0,2.8) + np.array([0,0,rng.uniform(2.4,3.4)])
        B = bezier(P[-1], P[-1]+d*0.6+np.array([0,0,1.4]), e, 6)
        tube(b, 'Kabuk_Koyu', B, np.linspace(0.26, 0.08, 6), seg=7)
        ends.append(e)
    blob(b, mats[1], (0,0,H-2.6), 2.9, rng, scale=(1.15,1.15,0.8), flat_bottom=0.45)
    for e in ends:
        blob(b, mats[rng.integers(0,2)], e+np.array([0,0,0.4]), rng.uniform(1.8,2.3), rng, scale=(1,1,0.8), flat_bottom=0.5)
    for _ in range(7):
        a = rng.uniform(0,6.28); r = rng.uniform(1.0,3.0)
        blob(b, mats[rng.integers(0,3)], (math.cos(a)*r, math.sin(a)*r, rng.uniform(6.4,8.0)), rng.uniform(1.1,1.6), rng, scale=(1,1,0.85), sub=1)
    return b, 'Mese — her yerde, genis yuvarlak tac'

def agac_kavak(rng):
    b = Builder(); H = 15.0
    P = trunk_path(H*0.8, (0.05,0.05), rng)
    tube(b, 'Kabuk_Acik', P, np.linspace(0.26, 0.05, len(P)), seg=9, rng=rng, rough=0.03)
    roots(b, 'Kabuk_Acik', 0.24, rng, k=4)
    mats = ['Yaprak_Yesil1','Yaprak_Yesil2','Yaprak_Sari']
    n = 9
    for i in range(n):
        t = i/(n-1); z = 3.2 + t*(H-4.6)
        w = 1.5*math.sin(math.pi*(0.18+0.8*t))**0.7 + 0.25
        c = P[np.argmin(abs(P[:,2]-z))]
        blob(b, mats[i%3], (c[0]+rng.uniform(-.2,.2), c[1]+rng.uniform(-.2,.2), z), w, rng, scale=(1,1,1.35), sub=2, bump=0.22)
    return b, 'Kavak — her yerde (yol kenari, dere), ince uzun sutun'

def agac_palmiye(rng, H=10.5, n_fr=20, name='Palmiye'):
    b = Builder()
    lean = (rng.uniform(0.9,1.6), rng.uniform(-0.4,0.4))
    p0 = np.array([0,0,-0.2]); p2 = np.array([lean[0],lean[1],H]); p1 = np.array([lean[0]*0.05, lean[1]*0.05, H*0.55])
    P = bezier(p0, p1, p2, 30)
    R = np.linspace(0.30, 0.20, 30); R[:3] *= [1.5,1.25,1.08]
    tube(b, 'Kabuk_Palmiye', P, R, seg=10, rings=0.12, cap=True)
    top = P[-1]
    blob(b, 'Kabuk_Palmiye', top+np.array([0,0,0.15]), 0.38, rng, scale=(1,1,1.1), sub=1, bump=0.3)
    for i in range(n_fr):
        yaw = i/n_fr*2*np.pi + rng.uniform(-.15,.15)
        upper = i % 2 == 0
        pitch = rng.uniform(0.35,0.75) if upper else rng.uniform(0.05,0.35)
        frond(b, 'Palmiye_Yaprak1' if upper else 'Palmiye_Yaprak2', top+np.array([0,0,0.25]), yaw, pitch,
              rng.uniform(3.8,4.6), rng.uniform(0.6,0.75), rng, droop=rng.uniform(0.7,1.1))
    for i in range(4):  # kuru sarkan yapraklar
        yaw = rng.uniform(0,6.28)
        frond(b, 'Palmiye_Kuru', top+np.array([0,0,-0.15]), yaw, -1.0, rng.uniform(2.0,2.6), 0.35, rng, n=6, droop=0.15)
    for i in range(3):  # hurma salkimi
        a = rng.uniform(0,6.28)
        blob(b, 'Hurma', top+np.array([math.cos(a)*0.4, math.sin(a)*0.4, -0.35]), 0.28, rng, scale=(1,1,1.4), sub=1, bump=0.4)
    return b, f'{name} — kiyi seridi, ince uzun govde + sapka gibi yaprak tacı'

def agac_fistikcami(rng):
    b = Builder(); H = 10.0
    P = trunk_path(6.2, (0.7,0.2), rng)
    tube(b, 'Kabuk_Kizil', P, np.linspace(0.36, 0.22, len(P)), seg=10, rng=rng, rough=0.05)
    roots(b, 'Kabuk_Kizil', 0.33, rng)
    mats = ['Igne_Orta','Igne_Acik','Igne_Koyu']
    ends = []
    for i in range(4):
        a = i/4*2*np.pi + rng.uniform(-.4,.4); d = np.array([math.cos(a), math.sin(a), 0])
        e = P[-1] + d*rng.uniform(2.2,3.2) + np.array([0,0,rng.uniform(2.0,2.6)])
        tube(b, 'Kabuk_Kizil', bezier(P[-1], P[-1]+d*0.5+np.array([0,0,1.6]), e, 6), np.linspace(0.2,0.07,6), seg=7)
        ends.append(e)
    # semsiye: yassi, genis, alti duz
    blob(b, mats[0], (P[-1][0], P[-1][1], H-1.2), 4.0, rng, scale=(1.15,1.05,0.32), flat_bottom=0.3, bump=0.14)
    for e in ends:
        blob(b, mats[rng.integers(0,3)], e+np.array([0,0,0.35]), rng.uniform(1.6,2.1), rng, scale=(1.2,1.2,0.45), flat_bottom=0.3, sub=2)
    return b, 'Fistik cami — Akdeniz/Ege kiyisi, semsiye tac'

def agac_zeytin(rng):
    b = Builder()
    roots(b, 'Kabuk_Gri', 0.4, rng, k=5)
    mats = ['Zeytin_Gumus1','Zeytin_Gumus2']
    tube(b, 'Kabuk_Gri', bezier(np.array([0,0,-0.15]), np.array([0.1,0,0.6]), np.array([0,0.1,1.2]), 5),
         [0.48,0.45,0.42,0.4,0.38], seg=10, rng=rng, rough=0.12, cap=False)
    for i in range(3):
        a = i/3*2*np.pi + rng.uniform(-.3,.3); d = np.array([math.cos(a), math.sin(a), 0])
        s = np.array([0,0.1,1.1]); e = s + d*rng.uniform(1.4,2.0) + np.array([0,0,rng.uniform(1.8,2.4)])
        B = bezier(s, s+d*0.2+np.array([rng.uniform(-.4,.4),rng.uniform(-.4,.4),1.2]), e, 7)
        tube(b, 'Kabuk_Gri', B, np.linspace(0.24,0.08,7), seg=8, rng=rng, rough=0.1)
        blob(b, mats[i%2], e+np.array([0,0,0.5]), rng.uniform(1.0,1.25), rng, scale=(1.2,1.2,0.75), flat_bottom=0.4, bump=0.28)
    for _ in range(9):
        a = rng.uniform(0,6.28); r = rng.uniform(0.8,2.4)
        blob(b, mats[rng.integers(0,2)], (math.cos(a)*r, math.sin(a)*r, rng.uniform(3.4,4.4)), rng.uniform(0.8,1.2), rng, scale=(1.1,1.1,0.8), sub=1, bump=0.3)
    return b, 'Zeytin — Ege kiyisi, bogumlu kisa govde, gumus-yesil tac'

def agac_koknar(rng):
    b = Builder(); H = 16.0
    P = trunk_path(H*0.95, (0.05,0.05), rng)
    tube(b, 'Kabuk_Koyu', P, np.linspace(0.34, 0.05, len(P)), seg=9, rng=rng, rough=0.03)
    roots(b, 'Kabuk_Koyu', 0.3, rng)
    mats = ['Igne_Koyu','Igne_Orta']
    nt = 10
    for i in range(nt):
        t = i/(nt-1); z = 1.6 + t*(H-3.0)
        r = 2.6*(1-t)**1.05 + 0.4
        c = P[np.argmin(abs(P[:,2]-z))]
        tier(b, mats[i%2], (c[0],c[1],z), r, 1.9-0.6*t, rng, lobes=rng.integers(7,10), droop=0.4, wav=0.18)
    return b, 'Goknar (Koknar) — yuksek rakim, sik dar konik'

def agac_ardic(rng):
    b = Builder()
    # ruzgarla egilmis, bogumlu kisa govde
    P = bezier(np.array([0,0,-0.15]), np.array([-0.6,0.2,1.6]), np.array([0.9,-0.1,3.2]), 9)
    tube(b, 'Kabuk_Kizil', P, np.linspace(0.32,0.12,9), seg=9, rng=rng, rough=0.14)
    roots(b, 'Kabuk_Kizil', 0.3, rng, k=6)
    mats = ['Ardic_Koyu','Ardic_Mavi']
    for i in range(3):
        s = P[rng.integers(3,7)]; d = rng.normal(size=3); d[2] = abs(d[2])*0.6; d /= np.linalg.norm(d)
        e = s + d*rng.uniform(1.0,1.6)
        tube(b, 'Kabuk_Kizil', bezier(s, (s+e)/2+np.array([0,0,0.3]), e, 5), np.linspace(0.12,0.04,5), seg=6)
        blob(b, mats[i%2], e+np.array([0,0,0.2]), rng.uniform(0.9,1.2), rng, scale=(1.3,1.2,0.7), bump=0.32, flat_bottom=0.4)
    for _ in range(5):
        c = P[-1] + rng.normal(size=3)*np.array([0.8,0.8,0.35]) + np.array([0.3,0,0.3])
        blob(b, mats[rng.integers(0,2)], c, rng.uniform(0.8,1.15), rng, scale=(1.3,1.1,0.75), bump=0.32, flat_bottom=0.4)
    return b, 'Ardic — yuksek rakim / kayalik, ruzgarla egilmis bodur'

def agac_sedir(rng):
    b = Builder(); H = 14.0
    P = trunk_path(H*0.92, (0.2,0.1), rng)
    tube(b, 'Kabuk_Gri', P, np.linspace(0.42, 0.07, len(P)), seg=10, rng=rng, rough=0.05)
    roots(b, 'Kabuk_Gri', 0.38, rng)
    mats = ['Sedir_Mavi1','Sedir_Mavi2']
    nt = 6
    for i in range(nt):  # Toros sediri: yatay, yassi katmanlar
        t = i/(nt-1); z = 3.6 + t*(H-5.0)
        c = P[np.argmin(abs(P[:,2]-z))]
        reach = 3.6*(1-t)**0.8 + 0.8
        k = 3 if i < nt-1 else 1
        for j in range(k):
            a = j/k*2*np.pi + i*1.1 + rng.uniform(-.3,.3); d = np.array([math.cos(a), math.sin(a), 0])
            e = c + d*reach*0.75 + np.array([0,0,0.3])
            if k > 1: tube(b, 'Kabuk_Gri', bezier(c, c+d*reach*0.4+np.array([0,0,0.4]), e, 4), np.linspace(0.11,0.04,4), seg=6)
            blob(b, mats[(i+j)%2], e if k > 1 else c+np.array([0,0,0.6]), reach*0.55 if k>1 else 1.3, rng,
                 scale=(1.45,1.3,0.36), flat_bottom=0.2, bump=0.24)
    return b, 'Toros sediri — yuksek rakim (Toroslar), yassi yatay katmanlar'

TREES = [
  ('SM_Agac_Genel_Karacam',  agac_karacam, 11),
  ('SM_Agac_Genel_Mese',     agac_mese,    12),
  ('SM_Agac_Genel_Kavak',    agac_kavak,   13),
  ('SM_Agac_Kiyi_Palmiye',   agac_palmiye, 21),
  ('SM_Agac_Kiyi_FistikCami',agac_fistikcami, 22),
  ('SM_Agac_Kiyi_Zeytin',    agac_zeytin,  23),
  ('SM_Agac_Yuksek_Goknar',  agac_koknar,  31),
  ('SM_Agac_Yuksek_Ardic',   agac_ardic,   32),
  ('SM_Agac_Yuksek_Sedir',   agac_sedir,   33),
]

# ---------------- GLB yazici ----------------
def write_glb(path, name, parts):
    bin_ = bytearray(); views=[]; accs=[]; prims=[]; mats=[]
    def push(arr, target):
        nonlocal bin_
        while len(bin_) % 4: bin_ += b'\0'
        off = len(bin_); bin_ += arr.tobytes()
        views.append({'buffer':0,'byteOffset':off,'byteLength':arr.nbytes,'target':target}); return len(views)-1
    gmin = np.full(3, 1e9); gmax = np.full(3, -1e9)
    for m,(V,N,F) in parts.items():
        # Z-yukari -> glTF Y-yukari:  (x, y, z) -> (x, z, -y)
        Vg = np.stack([V[:,0], V[:,2], -V[:,1]],1).astype(np.float32)
        Ng = np.stack([N[:,0], N[:,2], -N[:,1]],1).astype(np.float32)
        gmin = np.minimum(gmin, Vg.min(0)); gmax = np.maximum(gmax, Vg.max(0))
        iv = push(Vg, 34962); accs.append({'bufferView':iv,'componentType':5126,'count':len(Vg),'type':'VEC3','min':Vg.min(0).tolist(),'max':Vg.max(0).tolist()}); pa = len(accs)-1
        nv = push(Ng, 34962); accs.append({'bufferView':nv,'componentType':5126,'count':len(Ng),'type':'VEC3'}); na = len(accs)-1
        I = F.astype(np.uint32).ravel()
        ii = push(I, 34963); accs.append({'bufferView':ii,'componentType':5125,'count':len(I),'type':'SCALAR'}); ia = len(accs)-1
        mats.append({'name':m,'pbrMetallicRoughness':{'baseColorFactor':list(MATS[m])+[1.0],'metallicFactor':0.0,'roughnessFactor':0.9},
                     'doubleSided': m in DOUBLE})
        prims.append({'attributes':{'POSITION':pa,'NORMAL':na},'indices':ia,'material':len(mats)-1})
    while len(bin_) % 4: bin_ += b'\0'
    gl = {'asset':{'version':'2.0','generator':'SonMakas agac_uret.py'},'scene':0,'scenes':[{'nodes':[0]}],
          'nodes':[{'name':name,'mesh':0}],'meshes':[{'name':name,'primitives':prims}],
          'materials':mats,'accessors':accs,'bufferViews':views,'buffers':[{'byteLength':len(bin_)}]}
    js = json.dumps(gl, separators=(',',':')).encode()
    while len(js) % 4: js += b' '
    with open(path,'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12+8+len(js)+8+len(bin_)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(bin_), 0x004E4942)); f.write(bin_)
    return gmin, gmax

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True); rep = []
    for name, fn, seed in TREES:
        b, desc = fn(np.random.default_rng(seed))
        mn, mx = write_glb(os.path.join(out, name+'.glb'), name, b.merged())
        rep.append({'name':name,'aciklama':desc,'ucgen':b.tris(),'malzeme':list(b.parts.keys()),
                    'boyut_m':{'genislik_x':round(float(mx[0]-mn[0]),2),'derinlik':round(float(mx[2]-mn[2]),2),'yukseklik':round(float(mx[1]),2)}})
        print(f"{name:28s} {b.tris():6d} tris  h={mx[1]:.1f} m  w={mx[0]-mn[0]:.1f} m")
    json.dump(rep, open(os.path.join(out,'manifest.json'),'w'), ensure_ascii=False, indent=1)
