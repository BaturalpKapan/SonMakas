# SonMakas - sade (stilize) cim obegi uretici. Kullanim: python cim_uret.py CIKIS_KLASORU
import numpy as np, json, struct, sys, os, math

MATS = {
 'Cim_Dip':    (0.045,0.095,0.025),
 'Cim_Orta':   (0.095,0.200,0.045),
 'Cim_Uc1':    (0.170,0.320,0.060),
 'Cim_Uc2':    (0.140,0.290,0.055),
 'Cim_Uc3':    (0.220,0.360,0.075),
 'Kuru_Dip':   (0.110,0.090,0.040),
 'Kuru_Uc':    (0.330,0.265,0.110),
 'Cicek_Sari': (0.620,0.420,0.040),
 'Cicek_Beyaz':(0.760,0.730,0.640),
 'Cicek_Gobek':(0.520,0.300,0.030),
}
DOUBLE = set(MATS)

class B:
    def __init__(s): s.parts = {}
    def add(s, m, V, F, N):
        s.parts.setdefault(m, []).append((np.asarray(V,float), np.asarray(N,float), np.asarray(F,np.int64)))
    def merged(s):
        out = {}
        for m, l in s.parts.items():
            vs, ns, fs, o = [], [], [], 0
            for V,N,F in l: vs.append(V); ns.append(N); fs.append(F+o); o += len(V)
            out[m] = (np.vstack(vs), np.vstack(ns), np.vstack(fs))
        return out
    def tris(s): return sum(len(F) for l in s.parts.values() for _,_,F in l)

UP = np.array([0,0,1.0])

def blade(b, base, yaw, h, w, lean, bend, mats, rng):
    d = np.array([math.cos(yaw), math.sin(yaw), 0.0])
    side = np.array([-d[1], d[0], 0.0])
    ts = np.array([0.0, 0.38, 0.72, 1.0])
    widths = w * np.array([1.0, 0.85, 0.5, 0.0])
    pts = []
    for t in ts:
        off = d * (lean*t + bend*t*t) * h
        pts.append(base + off + UP*(h*t*(1-0.18*t*t*bend)))
    rows = [(pts[i] - side*widths[i]/2, pts[i] + side*widths[i]/2) for i in range(3)]
    tip = pts[3]
    n = UP*0.85 + d*0.15; n /= np.linalg.norm(n)
    seg = [(rows[0], rows[1], mats[0]), (rows[1], rows[2], mats[1])]
    for (a0,a1),(c0,c1),m in seg:
        V = [a0,a1,c1,c0]; F = [[0,1,2],[0,2,3]]
        b.add(m, V, F, [n]*4)
    (c0,c1) = rows[2]
    b.add(mats[2], [c0,c1,tip], [[0,1,2]], [n]*3)

def flower(b, base, h, r, mat, rng):
    stem_w = 0.006
    top = base + UP*h + rng.normal(0,0.01,3)*np.array([1,1,0])
    sv = [base + np.array([-stem_w,0,0]), base + np.array([stem_w,0,0]), top + np.array([stem_w*0.5,0,0]), top + np.array([-stem_w*0.5,0,0])]
    b.add('Cim_Orta', sv, [[0,1,2],[0,2,3]], [UP]*4)
    k = 6; ang = rng.uniform(0, 2*math.pi)
    V = [top + UP*0.004] + [top + r*np.array([math.cos(ang+2*math.pi*i/k), math.sin(ang+2*math.pi*i/k), 0.0]) for i in range(k)]
    F = [[0, 1+i, 1+(i+1)%k] for i in range(k)]
    b.add(mat, V, F, [UP]*len(V))
    c = [top + UP*0.008] + [top + UP*0.006 + r*0.35*np.array([math.cos(2*math.pi*i/4), math.sin(2*math.pi*i/4), 0]) for i in range(4)]
    b.add('Cicek_Gobek', c, [[0,1+i,1+(i+1)%4] for i in range(4)], [UP]*5)

def obek(rng, n=42, R=0.30, H=(0.13,0.26), dry=0.0, flowers=0, flower_mat='Cicek_Sari'):
    b = B()
    for i in range(n):
        rr = R*math.sqrt(rng.uniform(0,1))**1.2; a = rng.uniform(0, 2*math.pi)
        base = np.array([rr*math.cos(a), rr*math.sin(a), -0.02])
        yaw = a + rng.normal(0, 0.6)
        h = rng.uniform(*H) * (1.0 - 0.35*rr/R)
        w = rng.uniform(0.022, 0.034)
        lean = rng.uniform(0.05, 0.25) + 0.25*rr/R
        bend = rng.uniform(0.05, 0.35)
        if dry > rng.uniform(): mats = ('Kuru_Dip','Kuru_Uc','Kuru_Uc')
        else: mats = ('Cim_Dip','Cim_Orta', rng.choice(['Cim_Uc1','Cim_Uc2','Cim_Uc3']))
        blade(b, base, yaw, h, w, lean, bend, mats, rng)
    for i in range(flowers):
        rr = R*0.8*math.sqrt(rng.uniform(0,1)); a = rng.uniform(0, 2*math.pi)
        flower(b, np.array([rr*math.cos(a), rr*math.sin(a), -0.02]), rng.uniform(0.18,0.30), rng.uniform(0.018,0.026), flower_mat, rng)
    return b

SETS = [
  ('SM_CimSade_A',      dict(n=44, R=0.30, H=(0.14,0.26)), 11, 'yesil obek, orta'),
  ('SM_CimSade_B',      dict(n=36, R=0.26, H=(0.12,0.22)), 22, 'yesil obek, kisa'),
  ('SM_CimSade_C',      dict(n=50, R=0.34, H=(0.16,0.30)), 33, 'yesil obek, gur'),
  ('SM_CimSade_Kuru',   dict(n=38, R=0.28, H=(0.13,0.25), dry=0.55), 44, 'yari kuru, sarimsi'),
  ('SM_CimSade_CicekS', dict(n=30, R=0.26, H=(0.12,0.22), flowers=5, flower_mat='Cicek_Sari'), 55, 'sari cicekli'),
  ('SM_CimSade_CicekB', dict(n=30, R=0.26, H=(0.12,0.22), flowers=5, flower_mat='Cicek_Beyaz'), 66, 'beyaz cicekli'),
]

def write_glb(path, name, parts):
    bin_ = bytearray(); views=[]; accs=[]; prims=[]; mats=[]
    def push(arr, target):
        nonlocal bin_
        while len(bin_) % 4: bin_ += b'\0'
        off = len(bin_); bin_ += arr.tobytes()
        views.append({'buffer':0,'byteOffset':off,'byteLength':arr.nbytes,'target':target}); return len(views)-1
    gmin = np.full(3, 1e9); gmax = np.full(3, -1e9)
    for m,(V,N,F) in parts.items():
        Vg = np.stack([V[:,0], V[:,2], -V[:,1]],1).astype(np.float32)
        Ng = np.stack([N[:,0], N[:,2], -N[:,1]],1).astype(np.float32)
        gmin = np.minimum(gmin, Vg.min(0)); gmax = np.maximum(gmax, Vg.max(0))
        iv = push(Vg, 34962); accs.append({'bufferView':iv,'componentType':5126,'count':len(Vg),'type':'VEC3','min':Vg.min(0).tolist(),'max':Vg.max(0).tolist()}); pa=len(accs)-1
        nv = push(Ng, 34962); accs.append({'bufferView':nv,'componentType':5126,'count':len(Ng),'type':'VEC3'}); na=len(accs)-1
        I = F.astype(np.uint32).ravel()
        ii = push(I, 34963); accs.append({'bufferView':ii,'componentType':5125,'count':len(I),'type':'SCALAR'}); ia=len(accs)-1
        mats.append({'name':m,'pbrMetallicRoughness':{'baseColorFactor':list(MATS[m])+[1.0],'metallicFactor':0.0,'roughnessFactor':0.9},'doubleSided': m in DOUBLE})
        prims.append({'attributes':{'POSITION':pa,'NORMAL':na},'indices':ia,'material':len(mats)-1})
    while len(bin_) % 4: bin_ += b'\0'
    gl = {'asset':{'version':'2.0','generator':'SonMakas cim_uret.py'},'scene':0,'scenes':[{'nodes':[0]}],
          'nodes':[{'name':name,'mesh':0}],'meshes':[{'name':name,'primitives':prims}],
          'materials':mats,'accessors':accs,'bufferViews':views,'buffers':[{'byteLength':len(bin_)}]}
    js = json.dumps(gl, separators=(',',':')).encode()
    while len(js) % 4: js += b' '
    with open(path,'wb') as f:
        f.write(struct.pack('=III', 0x46546C67, 2, 12+8+len(js)+8+len(bin_)))
        f.write(struct.pack('=II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('=II', len(bin_), 0x004E4942)); f.write(bin_)
    return gmin, gmax

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True); rep = []
    for name, kw, seed, desc in SETS:
        b = obek(np.random.default_rng(seed), **kw)
        mn, mx = write_glb(os.path.join(out, name+'.glb'), name, b.merged())
        rep.append({'name':name,'aciklama':desc,'ucgen':b.tris(),'malzeme':sorted(b.parts.keys()),
                    'boyut_m':{'genislik':round(float(mx[0]-mn[0]),2),'yukseklik':round(float(mx[1]),2)}})
        print(f"{name:20s} {b.tris():4d} tris  w={mx[0]-mn[0]:.2f} h={mx[1]:.2f}")
    json.dump(rep, open(os.path.join(out,'manifest.json'),'w'), ensure_ascii=False, indent=1)
