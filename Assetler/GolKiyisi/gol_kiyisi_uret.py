# SonMakas — gol kiyisi asset'leri: kaya (dokulu), kamis obegi, saz obegi
# Kullanim: python gol_kiyisi_uret.py <cikis_klasoru>   (numpy + Pillow)
import numpy as np, json, struct, sys, os, math, io
from PIL import Image

# ---------------- ortak ----------------
def hex_lin(h):
    c = np.array([int(h[i:i+2],16) for i in (1,3,5)])/255.0
    return np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4).tolist()

def smooth_normals(V, F):
    N = np.zeros_like(V); fn = np.cross(V[F[:,1]]-V[F[:,0]], V[F[:,2]]-V[F[:,0]])
    for k in range(3): np.add.at(N, F[:,k], fn)
    l = np.linalg.norm(N, axis=1, keepdims=True); l[l==0] = 1; return N/l

def bezier(p0, p1, p2, n):
    t = np.linspace(0,1,n)[:,None]; return (1-t)**2*p0 + 2*(1-t)*t*p1 + t**2*p2

class Builder:
    def __init__(s): s.parts = {}
    def add(s, mat, V, F, N=None, two_sided=False):
        V = np.asarray(V,float); F = np.asarray(F,np.int64)
        if N is None: N = smooth_normals(V, F)
        s.parts.setdefault(mat, []).append((V,N,F))
        if two_sided:  # gercek arka yuz (alpha/two-sided malzeme gerekmez)
            s.parts[mat].append((V.copy(), -N, F[:, ::-1].copy()))
    def merged(s):
        out = {}
        for m,l in s.parts.items():
            o=0; vs=[];ns=[];fs=[]
            for V,N,F in l: vs.append(V); ns.append(N); fs.append(F+o); o+=len(V)
            out[m] = dict(V=np.vstack(vs), N=np.vstack(ns), F=np.vstack(fs))
        return out
    def tris(s): return sum(len(F) for l in s.parts.values() for _,_,F in l)

def tube(b, mat, P, R, seg=5, cap=True):
    P = np.asarray(P,float); R = np.asarray(R,float)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T,axis=1,keepdims=True)
    up = np.array([1.,0,0]) if abs(T[0][2]) > 0.9 else np.array([0,0,1.])
    n = np.cross(T[0], up); n /= np.linalg.norm(n); Ns=[n]
    for i in range(1,len(P)):
        n = Ns[-1]-np.dot(Ns[-1],T[i])*T[i]; n/=np.linalg.norm(n); Ns.append(n)
    Ns=np.array(Ns); Bs=np.cross(T,Ns); th=np.linspace(0,2*np.pi,seg,endpoint=False)
    V = np.vstack([P[i]+np.outer(np.cos(th)*R[i],Ns[i])+np.outer(np.sin(th)*R[i],Bs[i]) for i in range(len(P))])
    F=[]
    for i in range(len(P)-1):
        for j in range(seg):
            a=i*seg+j; c=i*seg+(j+1)%seg; F += [[a,c,c+seg],[a,c+seg,a+seg]]
    if cap:
        t=len(V); V=np.vstack([V, P[-1]+T[-1]*R[-1]*0.5]); k=(len(P)-1)*seg
        F += [[k+j, k+(j+1)%seg, t] for j in range(seg)]
    b.add(mat, V, F)

def blade(b, mat, base, yaw, L, W, arch, rng, n=5, fold=0.25, lean=0.15):
    """Yassi yaprak: tabandan uca daralan, kavisli, ortasi hafif katlanmis serit. Iki yuzlu."""
    d = np.array([math.cos(yaw), math.sin(yaw), 0.0]); side = np.array([-math.sin(yaw), math.cos(yaw), 0.0])
    V=[]
    for i in range(n+1):
        t=i/n
        # dikey baslar, disari dogru kavislenir
        p = np.array(base) + np.array([0,0,L*t*(1-arch*0.45*t)]) + d*(lean*L*t + arch*L*t*t*0.75)
        w = W*(1-t)**0.9 if i<n else 0.0
        if i==n: V += [p, p, p]; continue
        V += [p-side*w*0.5 - d*w*fold*0.3, p + d*w*fold*0.4, p+side*w*0.5 - d*w*fold*0.3]
    V=np.array(V); F=[]
    for i in range(n):
        a=i*3; F += [[a,a+3,a+4],[a,a+4,a+1],[a+1,a+4,a+5],[a+1,a+5,a+2]]
    F=np.array(F)
    if True:  # uc ucgenlerde dejenere olanlari at
        keep=[f for f in F if len({tuple(V[k]) for k in f})==3]; F=np.array(keep)
    b.add(mat, V, F, two_sided=True)

# ---------------- GLB yazici (doku destekli) ----------------
def write_glb(path, name, parts, matdefs, images=None):
    """parts: {mat: dict(V,N,F[,UV])} Z-yukari metre. matdefs: {mat: dict(color, rough, metal, tex...)}"""
    bin_=bytearray(); views=[]; accs=[]; prims=[]; mats=[]; imgs=[]; texs=[]
    def push(data, target=None):
        nonlocal bin_
        while len(bin_)%4: bin_+=b'\0'
        off=len(bin_); bin_+=data; v={'buffer':0,'byteOffset':off,'byteLength':len(data)}
        if target: v['target']=target
        views.append(v); return len(views)-1
    imgidx={}
    for key,png in (images or {}).items():
        iv=push(png); imgs.append({'name':key,'mimeType':'image/png','bufferView':iv})
        texs.append({'source':len(imgs)-1,'sampler':0}); imgidx[key]=len(texs)-1
    for m,p in parts.items():
        V,N,F=p['V'],p['N'],p['F']
        Vg=np.stack([V[:,0],V[:,2],-V[:,1]],1).astype(np.float32); Ng=np.stack([N[:,0],N[:,2],-N[:,1]],1).astype(np.float32)
        a={'POSITION':None}
        iv=push(Vg.tobytes(),34962); accs.append({'bufferView':iv,'componentType':5126,'count':len(Vg),'type':'VEC3','min':Vg.min(0).tolist(),'max':Vg.max(0).tolist()}); a['POSITION']=len(accs)-1
        iv=push(Ng.tobytes(),34962); accs.append({'bufferView':iv,'componentType':5126,'count':len(Ng),'type':'VEC3'}); a['NORMAL']=len(accs)-1
        if 'UV' in p:
            iv=push(p['UV'].astype(np.float32).tobytes(),34962); accs.append({'bufferView':iv,'componentType':5126,'count':len(Vg),'type':'VEC2'}); a['TEXCOORD_0']=len(accs)-1
        I=F.astype(np.uint32).ravel(); iv=push(I.tobytes(),34963); accs.append({'bufferView':iv,'componentType':5125,'count':len(I),'type':'SCALAR'})
        md=matdefs[m]; pbr={'baseColorFactor':md.get('color',[1,1,1])+[1.0],'metallicFactor':md.get('metal',0.0),'roughnessFactor':md.get('rough',0.9)}
        mt={'name':m,'pbrMetallicRoughness':pbr}
        if 'base_tex' in md: pbr['baseColorTexture']={'index':imgidx[md['base_tex']]}
        if 'mr_tex' in md: pbr['metallicRoughnessTexture']={'index':imgidx[md['mr_tex']]}
        if 'normal_tex' in md: mt['normalTexture']={'index':imgidx[md['normal_tex']]}
        mats.append(mt); prims.append({'attributes':a,'indices':len(accs)-1,'material':len(mats)-1})
    while len(bin_)%4: bin_+=b'\0'
    g={'asset':{'version':'2.0','generator':'SonMakas gol_kiyisi_uret.py'},'scene':0,'scenes':[{'nodes':[0]}],
       'nodes':[{'name':name,'mesh':0}],'meshes':[{'name':name,'primitives':prims}],'materials':mats,
       'accessors':accs,'bufferViews':views,'buffers':[{'byteLength':len(bin_)}]}
    if imgs: g.update(images=imgs,textures=texs,samplers=[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}])
    js=json.dumps(g,separators=(',',':')).encode()
    while len(js)%4: js+=b' '
    with open(path,'wb') as f:
        f.write(struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(bin_)))
        f.write(struct.pack('<II',len(js),0x4E4F534A)); f.write(js); f.write(struct.pack('<II',len(bin_),0x004E4942)); f.write(bin_)

# ---------------- 3B gurultu ----------------
class Noise3:
    def __init__(s, seed): s.r=np.random.default_rng(seed); s.perm=s.r.permutation(256); s.vals=s.r.uniform(-1,1,256)
    def _h(s,i,j,k): return s.vals[s.perm[(s.perm[(s.perm[i&255]+j)&255]+k)&255]]
    def value(s,P):
        P=np.asarray(P); i=np.floor(P).astype(int); f=P-i; u=f*f*(3-2*f); out=0
        for dx in (0,1):
            for dy in (0,1):
                for dz in (0,1):
                    w=(u[:,0] if dx else 1-u[:,0])*(u[:,1] if dy else 1-u[:,1])*(u[:,2] if dz else 1-u[:,2])
                    out=out+w*s._h(i[:,0]+dx,i[:,1]+dy,i[:,2]+dz)
        return out
    def fbm(s,P,oct=5,freq=1.0,gain=0.5):
        a=1.0; t=0; n=0
        for o in range(oct): t=t+a*s.value(P*freq+o*17.3); n+=a; a*=gain; freq*=2.03
        return t/n

# ---------------- 1) KAYA ----------------
def icosphere(sub):
    t=(1+5**0.5)/2
    V=[[-1,t,0],[1,t,0],[-1,-t,0],[1,-t,0],[0,-1,t],[0,1,t],[0,-1,-t],[0,1,-t],[t,0,-1],[t,0,1],[-t,0,-1],[-t,0,1]]
    F=[[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],[3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]]
    V=[np.array(v,float)/np.linalg.norm(v) for v in V]
    for _ in range(sub):
        c={}; NF=[]
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in c: m=V[a]+V[b]; V.append(m/np.linalg.norm(m)); c[k]=len(V)-1
            return c[k]
        for a,b,d in F: ab,bd,da=mid(a,b),mid(b,d),mid(d,a); NF+=[[a,ab,da],[b,bd,ab],[d,da,bd],[ab,bd,da]]
        F=NF
    return np.array(V),np.array(F)

# Kaya tipleri: (ad, aciklama, parametreler)
KAYA_TIPLERI = [
  ('SM_GolKayasi_Yuvarlak', 'Yuvarlak, yassi kiyi tasi (60 cm)',
     dict(seed=7,  size=0.60, ratio=(1,0.87,0.57), cuts=9,  cut=(0.72,0.88), cut_k=0.75, lump=0.22, tint=(0.47,0.44,0.40))),
  ('SM_GolKayasi_Yassi',    'Yassi basamak / oturma tasi (80 cm, 18 cm)',
     dict(seed=21, size=0.80, ratio=(1,0.72,0.22), cuts=7,  cut=(0.80,0.92), cut_k=0.8,  lump=0.16, tint=(0.50,0.47,0.42))),
  ('SM_GolKayasi_Buyuk',    'Buyuk kiyi kayasi (1.4 m)',
     dict(seed=33, size=1.40, ratio=(1,0.80,0.62), cuts=12, cut=(0.70,0.86), cut_k=0.85, lump=0.25, tint=(0.44,0.43,0.41), detail=1.6)),
  ('SM_GolKayasi_Kirik',    'Koseli, kirik kaya (70 cm)',
     dict(seed=44, size=0.70, ratio=(1,0.80,0.65), cuts=14, cut=(0.50,0.75), cut_k=1.0,  lump=0.08, tint=(0.43,0.42,0.40), flat=True)),
  ('SM_GolKayasi_Sivri',    'Dik duran, uzun kaya (1.0 m boy)',
     dict(seed=55, size=0.55, ratio=(0.85,0.75,1.4), cuts=10, cut=(0.70,0.85), cut_k=0.9, lump=0.18, tint=(0.46,0.43,0.38))),
  ('SM_GolKayasi_Cakil',    'Cakil obegi: 6 kucuk yuvarlak tas (50 cm)',
     dict(seed=66, size=0.50, cluster=6, ratio=(1,0.85,0.5), cuts=4, cut=(0.80,0.92), cut_k=0.6, lump=0.15, tint=(0.52,0.49,0.45))),
]

def _tas(rng, nz, sub, ratio, cuts, cut, cut_k, lump):
    V,F=icosphere(sub); V=V.copy()
    V=V*(1+lump*nz.fbm(V*1.2+rng.uniform(0,50,3),oct=3))[:,None]
    for _ in range(cuts):
        n=rng.normal(size=3); n/=np.linalg.norm(n); d=rng.uniform(*cut); over=V@n-d
        V=V-np.where(over>0,over*cut_k,0)[:,None]*n
    return V*np.array(ratio), F

def kaya_geo(p):
    rng=np.random.default_rng(p['seed']); nz=Noise3(p['seed'])
    if p.get('cluster'):
        Vs=[];Fs=[];comp=[];o=0
        spots=[(0,0,0.75)]+[(math.cos(a)*0.95,math.sin(a)*0.85,rng.uniform(0.4,0.6)) for a in np.linspace(0,6.28,p['cluster'],endpoint=False)[1:]+rng.uniform(-.3,.3,p['cluster']-1)]
        for k,(x,y,s) in enumerate(spots):
            V,F=_tas(rng,nz,2,p['ratio'],p['cuts'],p['cut'],p['cut_k'],p['lump'])
            V=V*s*np.array([1,1,rng.uniform(0.8,1.1)]); V=V@_rotz(rng.uniform(0,6.28)).T
            V[:,2]-=V[:,2].min()+0.06*s; V+=np.array([x,y,0])
            Vs.append(V);Fs.append(F+o);comp+= [k]*len(F); o+=len(V)
        V=np.vstack(Vs);F=np.vstack(Fs);comp=np.array(comp)
        V[:,2]=np.maximum(V[:,2],0.0)
    else:
        V,F=_tas(rng,nz,3,p['ratio'],p['cuts'],p['cut'],p['cut_k'],p['lump']); comp=np.zeros(len(F),int)
        zmin=V[:,2].min(); fl=0.08*p['ratio'][2]/0.57
        V[:,2]=np.where(V[:,2]<zmin+fl, zmin+fl-(zmin+fl-V[:,2])*0.25, V[:,2])
    V[:,:2]-=(V[:,:2].max(0)+V[:,:2].min(0))/2; V[:,2]-=V[:,2].min()
    V*=p['size']/(V[:,0].max()-V[:,0].min())
    if p.get('flat'):  # koseli tas: her yuzun kendi vertexleri -> keskin kenarlar
        V=V[F.ravel()]; F=np.arange(len(V)).reshape(-1,3)
    return V,F,comp

def _rotz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])

AXES={0:(np.array([0,1,0]),np.array([0,0,-1])),1:(np.array([0,-1,0]),np.array([0,0,-1])),
      2:(np.array([-1,0,0]),np.array([0,0,-1])),3:(np.array([1,0,0]),np.array([0,0,-1])),
      4:(np.array([1,0,0]),np.array([0,-1,0])),5:(np.array([1,0,0]),np.array([0,1,0]))}

def kaya_uv(V,F,comp,TEX,flat=False):
    N=smooth_normals(V,F)
    if flat:
        fn_=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); fn_/=np.linalg.norm(fn_,axis=1,keepdims=True)+1e-12
        N=np.zeros_like(V); N[F.ravel()]=np.repeat(fn_,3,0)
    fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); ax=np.argmax(np.abs(fn),1); sg=np.sign(fn[np.arange(len(F)),ax])
    chart=ax*2+(sg<0); key=comp*6+chart
    charts=[]
    for k in np.unique(key):
        idx=np.where(key==k)[0]; Fc=F[idx]; uniq,inv=np.unique(Fc.ravel(),return_inverse=True)
        ua,va=AXES[k%6]; u=V[uniq]@ua; v=V[uniq]@va
        charts.append(dict(uniq=uniq,F=inv.reshape(-1,3),u=u-u.min(),v=v-v.min(),w=u.max()-u.min(),h=v.max()-v.min(),ax=k%6))
    pad=6/TEX
    def pack(s):
        x=y=rowh=0; pos=[]
        for c in sorted(range(len(charts)),key=lambda i:-charts[i]['h']):
            w=charts[c]['w']*s+2*pad; h=charts[c]['h']*s+2*pad
            if x+w>1: x=0; y+=rowh; rowh=0
            pos.append((c,x,y)); x+=w; rowh=max(rowh,h)
        return pos, y+rowh<=1
    lo,hi=0.1,50
    for _ in range(40):
        m=(lo+hi)/2; _,ok=pack(m); lo,hi=(m,hi) if ok else (lo,m)
    pos,_=pack(lo); s=lo
    nV=[];nN=[];nUV=[];nF=[];nT=[];o=0
    for c,x,y in pos:
        ch=charts[c]
        nV.append(V[ch['uniq']]); nN.append(N[ch['uniq']]); nUV.append(np.stack([x+pad+ch['u']*s, y+pad+ch['v']*s],1))
        nF.append(ch['F']+o); nT.append(np.tile(AXES[ch['ax']][0],(len(ch['uniq']),1))); o+=len(ch['uniq'])
    return np.vstack(nV),np.vstack(nN),np.vstack(nUV),np.vstack(nF),np.vstack(nT).astype(float)

def kaya(p, TEX=1024):
    nz=Noise3(p['seed']+1000); V0,F0,comp=kaya_geo(p); H=V0[:,2].max()
    V2,N2,UV,F2,tang=kaya_uv(V0,F0,comp,TEX,p.get('flat',False))
    T=TEX; pos=np.zeros((T,T,3)); nor=np.zeros((T,T,3)); tu=np.zeros((T,T,3)); mask=np.zeros((T,T),bool); P=UV*T
    for f in F2:
        p_=P[f]; x0=max(int(p_[:,0].min())-1,0); x1=min(int(p_[:,0].max())+2,T-1); y0=max(int(p_[:,1].min())-1,0); y1=min(int(p_[:,1].max())+2,T-1)
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
        d=(p_[1,0]-p_[0,0])*(p_[2,1]-p_[0,1])-(p_[2,0]-p_[0,0])*(p_[1,1]-p_[0,1])
        if abs(d)<1e-12: continue
        w1=((X-p_[0,0])*(p_[2,1]-p_[0,1])-(p_[2,0]-p_[0,0])*(Y-p_[0,1]))/d; w2=((p_[1,0]-p_[0,0])*(Y-p_[0,1])-(X-p_[0,0])*(p_[1,1]-p_[0,1]))/d; w0=1-w1-w2
        m=(w0>=-0.02)&(w1>=-0.02)&(w2>=-0.02)
        if not m.any(): continue
        W=np.stack([w0,w1,w2],-1)[m]; ys=(Y[m]-.5).astype(int); xs=(X[m]-.5).astype(int)
        pos[ys,xs]=W@V2[f]; nor[ys,xs]=W@N2[f]; tu[ys,xs]=W@tang[f]; mask[ys,xs]=True
    pm=pos[mask]; nm=nor[mask]; nm/=np.linalg.norm(nm,axis=1,keepdims=True)
    det=p.get('detail',1.0)/max(p['size'],0.3)*0.6   # buyuk kayada ayni fiziksel olcekte detay
    def height(Pp):
        a=nz.fbm(Pp*9.0*det,oct=5); r=1-np.abs(nz.fbm(Pp*4.0*det+3.1,oct=3))*2
        return 0.6*a+0.4*r**3
    h=height(pm); eps=0.003/det
    g=np.stack([(height(pm+np.array([eps,0,0]))-h),(height(pm+np.array([0,eps,0]))-h),(height(pm+np.array([0,0,eps]))-h)],1)/eps
    g-=(g*nm).sum(1,keepdims=True)*nm
    pn=nm-g*0.009/det; pn/=np.linalg.norm(pn,axis=1,keepdims=True)
    t=tu[mask]; t-=(t*nm).sum(1,keepdims=True)*nm; t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9
    bt=np.cross(nm,t); tn=np.stack([(pn*t).sum(1),(pn*bt).sum(1),(pn*nm).sum(1)],1)
    hz=pm[:,2]/H
    wet=np.clip((0.30-hz)/0.22,0,1)**1.3
    var=nz.fbm(pm*3.0*det+7,oct=3); spk=nz.fbm(pm*40*det+2,oct=2)
    base=np.array(p['tint'])*(1+0.09*var[:,None]+0.07*spk[:,None]+0.10*(h[:,None]-0.1))
    lichen=np.clip((nz.fbm(pm*6*det+11,oct=3)-0.25)*3,0,1)*np.clip(nm[:,2],0,1)*(1-wet)
    base=base*(1-0.35*lichen[:,None])+np.array([0.52,0.50,0.38])*0.35*lichen[:,None]
    base*=(1-np.clip(-(h-0.05)*0.9,0,0.18))[:,None]
    base=base*(1-0.42*wet[:,None])
    rough=np.clip(0.88-0.08*h-0.38*wet,0.3,1)
    def img(vals,ch): a=np.zeros((T,T,ch)); a[mask]=vals.reshape(-1,ch); return a
    BC=img(np.clip(base,0,1),3); NM=img(tn*0.5+0.5,3); RG=img(rough,1); mk=mask.copy()
    for _ in range(10):
        for A in (BC,NM,RG):
            acc=np.zeros_like(A); cnt=np.zeros((T,T,1))
            for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
                acc+=np.roll(np.roll(A*mk[...,None],dy,0),dx,1); cnt+=np.roll(np.roll(mk,dy,0),dx,1)[...,None]
            fill=(~mk)&(cnt[...,0]>0); A[fill]=acc[fill]/cnt[fill]
        mk2=mk.copy()
        for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)): mk2|=np.roll(np.roll(mk,dy,0),dx,1)
        mk=mk2
    NM[~mk]=[0.5,0.5,1.0]; BC[~mk]=np.array(p['tint'])*0.85; RG[~mk]=0.85
    toU8=lambda a:(np.clip(a,0,1)*255+0.5).astype(np.uint8)
    orm=np.dstack([np.ones((T,T)),RG[...,0],np.zeros((T,T))])
    texs=dict(BaseColor=Image.fromarray(toU8(BC)),Normal=Image.fromarray(toU8(NM)),Roughness=Image.fromarray(toU8(RG[...,0]),'L'),ORM=Image.fromarray(toU8(orm)))
    return dict(V=V2,N=N2,F=F2,UV=UV), texs, len(F2)

# ---------------- 2) KAMIS (cattail) ----------------
KAMIS_TIPLERI = [
  ('SM_GolKamisi_A', 'Dolgun obek: 13 sap, 11 basak', dict(seed=5,  n=13, heads=11, dry=0.25, bend=0.06, leaves=9,  spread=0.15, h=1.5)),
  ('SM_GolKamisi_B', 'Seyrek, egik ve kurumus: 10 sap, 7 basak', dict(seed=17, n=10, heads=7,  dry=0.55, bend=0.10, leaves=7,  spread=0.17, h=1.55)),
  ('SM_GolKamisi_C', 'Genc, yesil, sik: 15 sap, 5 basak, bol yaprak', dict(seed=29, n=15, heads=5,  dry=0.08, bend=0.05, leaves=12, spread=0.13, h=1.4)),
]
def kamis(seed=5, n=13, heads=11, dry=0.25, bend=0.06, leaves=9, spread=0.15, h=1.5):
    rng=np.random.default_rng(seed); b=Builder()
    G,D,H_='Kamis_Yesil','Kamis_Kuru','Kamis_Basak'
    order=rng.permutation(n)
    for i in range(n):
        a=rng.uniform(0,6.28); r=spread*math.sqrt(rng.uniform(0,1)); base=np.array([math.cos(a)*r,math.sin(a)*r,-0.03])
        has_head=order[i]<heads
        hgt=rng.uniform(1.15,1.5) if has_head else rng.uniform(0.85,1.15)
        lean=rng.normal(size=2)*bend+base[:2]*0.35
        top=base+np.array([lean[0],lean[1],hgt]); mid=(base+top)/2+np.array([*(rng.normal(size=2)*0.03),0])
        P=bezier(base,mid,top,6); tube(b,D if rng.random()<dry else G,P,np.linspace(0.009,0.005,6),seg=5,cap=False)
        if has_head:  # basak: silindir + ince uc
            tdir=(P[-1]-P[-2])/np.linalg.norm(P[-1]-P[-2]); hl=rng.uniform(0.14,0.2); s0=top-tdir*hl*1.05
            Q=np.array([s0+tdir*hl*t for t in (0,0.06,0.5,0.94,1.0)])
            rr=rng.uniform(0.022,0.027); tube(b,H_,Q,[0.009,rr,rr*1.03,rr,0.009],seg=8,cap=True)
            tube(b,G,np.array([top,top+tdir*0.07,top+tdir*0.12]),[0.004,0.003,0.0015],seg=4,cap=True)
        else:
            tube(b,G,np.array([top,top+np.array([0,0,0.001])]),[0.005,0.004],seg=5,cap=True)
    for i in range(leaves):  # uzun yassi yapraklar, bazilari egik
        a=i/leaves*6.28+rng.uniform(-.3,.3); r=rng.uniform(0.03,spread*0.85); base=np.array([math.cos(a)*r,math.sin(a)*r,-0.03])
        blade(b,D if rng.random()<dry+0.05 else G,base,a+rng.uniform(-.5,.5),rng.uniform(0.9,1.35),rng.uniform(0.028,0.04),
              arch=rng.uniform(0.08,0.25) if i%3 else rng.uniform(0.0,0.08),rng=rng,n=6,lean=0.03)
    mats={G:dict(color=hex_lin('#556A59')),D:dict(color=hex_lin('#C4AE90')),H_:dict(color=hex_lin('#634536'))}
    return b,mats

# ---------------- 3) SAZ (sedge) ----------------
SAZ_TIPLERI = [
  ('SM_GolSazi_A', 'Dolgun, kavisli obek: 44 yaprak', dict(seed=9,  n=44, dry=0.30, arch=0.42, lean=0.08, L=(0.45,0.72), base_r=0.07, h=0.6)),
  ('SM_GolSazi_B', 'Kisa, dik ve kuru agirlikli: 50 yaprak', dict(seed=19, n=50, dry=0.55, arch=0.30, lean=0.05, L=(0.38,0.58), base_r=0.06, h=0.5)),
  ('SM_GolSazi_C', 'Uzun, sarkan, yesil: 36 yaprak', dict(seed=27, n=36, dry=0.12, arch=0.55, lean=0.10, L=(0.55,0.85), base_r=0.05, h=0.62)),
]
def saz(seed=9, n=44, dry=0.3, arch=0.42, lean=0.08, L=(0.45,0.72), base_r=0.07, h=0.6):
    rng=np.random.default_rng(seed); b=Builder(); G,D='Saz_Yesil','Saz_Kuru'
    for i in range(n):
        a=rng.uniform(0,6.28); r=base_r*math.sqrt(rng.uniform(0,1)); base=np.array([math.cos(a)*r,math.sin(a)*r,-0.02])
        inner=r/base_r
        Ln=rng.uniform(*L)*(1.05-0.25*inner)
        ar=0.12+arch*inner*rng.uniform(0.6,1.0)
        blade(b,D if rng.random()<dry else G,base,a+rng.uniform(-.25,.25),Ln,rng.uniform(0.012,0.018),ar,rng,n=4,lean=0.03+lean*inner,fold=0.35)
    mats={G:dict(color=hex_lin('#556A59')),D:dict(color=hex_lin('#C4AE90'))}
    return b,mats

# ---------------- 4) NILUFER (water lily) ----------------
PAD_MATS = ['Nilufer_Yaprak', 'Nilufer_Yaprak_Koyu', 'Nilufer_Yaprak_Zeytin']
NILUFER_MATS = {'Nilufer_Yaprak':dict(color=hex_lin('#556A59')), 'Nilufer_Yaprak_Koyu':dict(color=hex_lin('#4A5D4D')),
                'Nilufer_Yaprak_Zeytin':dict(color=hex_lin('#59644A')), 'Nilufer_Tac':dict(color=hex_lin('#F0D9AD')),
                'Nilufer_Merkez':dict(color=hex_lin('#BC9C65'))}

def pad(b, mat, c, R, rng, t=0.025, seg=None, rot=None, notch=0.075):
    """Yuvarlak, ince centikli, pahli kenarli yassi yaprak. Alt yuzey z=c[2]."""
    seg = seg or int(np.clip(R*60, 14, 32))
    rot = rng.uniform(0,6.28) if rot is None else rot
    prof = [(0.90,t),(0.975,t*0.78),(1.0,t*0.42),(0.955,0.0)]      # (yaricap orani, z) — pahli kenar
    a = rot + np.linspace(notch, 2*np.pi-notch, seg+1)
    wob = 1 + 0.03*np.sin(3*a+rng.uniform(0,6)) + rng.uniform(-0.01,0.01,len(a))
    lift = 0.004*np.sin(2*a+rng.uniform(0,6))                          # hafif dalgali kenar
    V=[]; 
    for k,(rf,z) in enumerate(prof):
        for j in range(len(a)):
            r=R*rf*wob[j]; V.append([c[0]+math.cos(a[j])*r, c[1]+math.sin(a[j])*r, c[2]+z+(lift[j] if k<3 else 0)])
    n=len(a); top=len(V); V.append([c[0],c[1],c[2]+t]); bot=len(V); V.append([c[0],c[1],c[2]]); F=[]
    for j in range(n-1):
        F.append([top, j, j+1])                                         # ust yuz
        for k in range(len(prof)-1):
            a0=k*n+j; F += [[a0, a0+n, a0+n+1],[a0, a0+n+1, a0+1]]
        l=(len(prof)-1)*n+j; F.append([bot, l+1, l])                   # alt yuz
    for j,sgn in ((0,1),(n-1,-1)):                                      # centik yan yuzleri
        ring=[top]+[k*n+j for k in range(len(prof))]+[bot]
        for q in range(1,len(ring)-1):
            f=[ring[0],ring[q],ring[q+1]]; F.append(f if sgn<0 else f[::-1])
    V=np.array(V); F=np.array(F)
    # yuz yonlerini disari dogru garantile
    cen=np.array([c[0],c[1],c[2]+t/2]); fc=V[F].mean(1); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    flip=((fc-cen)*fn).sum(1)<0; F[flip]=F[flip][:,::-1]
    # keskin kenarlar icin: ust/alt yuz ve yanlar ayri normal gruplari
    b.add(mat, V[F.ravel()], np.arange(len(F)*3).reshape(-1,3), N=_group_normals(V,F))

def _group_normals(V,F,ang=40):
    """Yuz normallerini komsulara gore yumusat, ang derecesinden keskin kenarlarda ayir."""
    fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); fa=np.linalg.norm(fn,axis=1,keepdims=True); fu=fn/(fa+1e-12)
    vf={}
    for i,f in enumerate(F):
        for v in f: vf.setdefault(v,[]).append(i)
    cosT=math.cos(math.radians(ang)); N=np.zeros((len(F)*3,3))
    for i,f in enumerate(F):
        for k,v in enumerate(f):
            nb=[q for q in vf[v] if fu[q]@fu[i]>cosT]; n=fn[nb].sum(0); N[i*3+k]=n/(np.linalg.norm(n)+1e-12)
    return N

def petal(b, mat, base, yaw, L, W, tilt, curl=0.25, n=4):
    d=np.array([math.cos(yaw),math.sin(yaw),0.]); side=np.array([-math.sin(yaw),math.cos(yaw),0.])
    V=[]
    for i in range(n+1):
        t=i/n; ang=tilt+curl*t
        p=np.array(base)+d*L*t*math.cos(ang)*0.9+np.array([0,0,L*t*math.sin(ang)])
        w=W*math.sin(math.pi*min(1,0.15+t*0.9))**0.8 if i<n else 0
        V += [p-side*w*0.5+np.array([0,0,w*0.15]), p, p+side*w*0.5+np.array([0,0,w*0.15])]
    V=np.array(V); F=[]
    for i in range(n):
        a=i*3; F += [[a,a+3,a+4],[a,a+4,a+1],[a+1,a+4,a+5],[a+1,a+5,a+2]]
    F=np.array([f for f in F if len({tuple(V[k]) for k in f})==3])
    b.add(mat,V,F,two_sided=True)

def cicek(b, c, rng, R=0.12):
    """Acik nilufer: 2 kat x 8 fildisi tac yaprak + sari merkez."""
    for layer,(cnt,tilt,Lf) in enumerate(((8,0.35,1.0),(8,0.85,0.8))):
        for i in range(cnt):
            yaw=i/cnt*2*np.pi+layer*np.pi/cnt+rng.uniform(-.08,.08)
            petal(b,'Nilufer_Tac',(c[0],c[1],c[2]+0.005+0.006*layer),yaw,R*Lf,R*0.42,tilt,curl=0.3)
    tube(b,'Nilufer_Merkez',np.array([c, c+np.array([0,0,0.035])]),[R*0.24,R*0.22],seg=10,cap=True)
    for i in range(10):  # ercik halkasi
        a=i/10*2*np.pi; q=np.array([c[0]+math.cos(a)*R*0.22, c[1]+math.sin(a)*R*0.22, c[2]+0.03])
        tube(b,'Nilufer_Merkez',np.array([q, q+np.array([math.cos(a)*0.006, math.sin(a)*0.006, 0.02])]),[0.004,0.002],seg=4,cap=True)

def tomurcuk(b, c, rng, h=0.12):
    """Kapali tomurcuk: kisa sap + fildisi sivri govde + yesil canak."""
    tube(b,'Nilufer_Yaprak',np.array([c, c+np.array([0,0,0.05])]),[0.008,0.009],seg=6,cap=False)
    zs=np.linspace(0,1,7); prof=np.sin(np.pi*np.clip(zs*1.05,0,1))**0.7*0.032+0.004; prof[-1]=0.001
    P=np.array([c+np.array([0,0,0.045+z*h]) for z in zs]); tube(b,'Nilufer_Tac',P,prof,seg=10,cap=True)
    for i in range(4):  # canak yapraklari
        a=i/4*2*np.pi+0.4; petal(b,'Nilufer_Yaprak',(c[0],c[1],c[2]+0.045),a,h*0.55,0.035,1.15,curl=0.25,n=3)

NILUFER_TIPLERI = [
  ('SM_GolNiluferi_01','Tek buyuk yaprak, 0.5 m'),
  ('SM_GolNiluferi_02','3 ust uste binen yaprak, 1.0 m'),
  ('SM_GolNiluferi_03','6 farkli boyda yaprak, 1.5 m'),
  ('SM_GolNiluferi_04','3 yaprak + kapali tomurcuk + acik cicek, 1.0 m'),
]
def nilufer(kind, seed=3):
    rng=np.random.default_rng(seed+kind); b=Builder()
    def cluster(items):
        for i,(x,y,R) in enumerate(items):
            pad(b, PAD_MATS[i%3], (x,y,0.007*i), R, rng)
    if kind==1: pad(b,'Nilufer_Yaprak',(0,0,0),0.25,rng,seg=32)
    elif kind==2: cluster([(x*1.05,y*1.05,R*1.05) for x,y,R in [(-0.22,0.05,0.27),(0.20,0.14,0.24),(0.05,-0.20,0.25)]])
    elif kind==3: cluster([(x*1.14,y*1.14,R*1.14) for x,y,R in [(-0.38,0.10,0.30),(0.12,0.25,0.25),(0.40,-0.12,0.24),(-0.05,-0.28,0.20),(-0.53,-0.30,0.15),(0.50,0.38,0.14)]])
    elif kind==4:
        cluster([(-0.21,0.0,0.29),(0.23,0.17,0.25),(0.15,-0.26,0.23)])
        cicek(b,np.array([-0.15,0.02,0.025]),rng)
        tomurcuk(b,np.array([0.40,-0.06,0.0]),rng)
    return b

def fit(b, h=None, w=None):
    """olcek kontrolu: pivot alt orta, hedef yukseklik/genislige olcekle"""
    allV=np.vstack([V for l in b.parts.values() for V,_,_ in l])
    off=np.array([(allV[:,0].max()+allV[:,0].min())/2,(allV[:,1].max()+allV[:,1].min())/2,0])
    s=1.0
    if h: s=h/allV[:,2].max()
    for m,l in b.parts.items(): b.parts[m]=[((V-off)*s,N,F) for V,N,F in l]
    allV=np.vstack([V for l in b.parts.values() for V,_,_ in l]); return allV.min(0),allV.max(0)

if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else '.'; os.makedirs(out,exist_ok=True); rep={}
    # kayalar
    for name,desc,prm in KAYA_TIPLERI:
        part,texs,nt=kaya(prm)
        for k,im in texs.items():
            if k!='ORM': im.save(os.path.join(out,f'T_{name[3:]}_{k}.png'))
        pngs={}
        for k in ('BaseColor','Normal','ORM'):
            bio=io.BytesIO(); texs[k].save(bio,'PNG'); pngs[k]=bio.getvalue()
        mat='M_'+name[3:]
        write_glb(os.path.join(out,name+'.glb'),name,{mat:part},
                  {mat:dict(color=[1,1,1],rough=1.0,metal=1.0,base_tex='BaseColor',mr_tex='ORM',normal_tex='Normal')},pngs)
        V=part['V']; rep[name]=dict(aciklama=desc,ucgen=nt,boyut_m=(V.max(0)-V.min(0)).round(3).tolist())
        print(name, rep[name])
    # kamis ve saz cesitleri
    for liste,fn in ((KAMIS_TIPLERI,kamis),(SAZ_TIPLERI,saz)):
        for name,desc,prm in liste:
            prm=dict(prm); hh=prm.pop('h'); b,m=fn(**prm); mn,mx=fit(b,h=hh)
            write_glb(os.path.join(out,name+'.glb'),name,b.merged(),{k:dict(v,rough=0.9,metal=0.0) for k,v in m.items()})
            rep[name]=dict(aciklama=desc,ucgen=b.tris(),boyut_m=(mx-mn).round(3).tolist()); print(name,rep[name])
    # nilufer seti
    for k,(name,desc) in enumerate(NILUFER_TIPLERI,1):
        b=nilufer(k); allV=np.vstack([V for l in b.parts.values() for V,_,_ in l])
        off=np.array([(allV[:,0].max()+allV[:,0].min())/2,(allV[:,1].max()+allV[:,1].min())/2,allV[:,2].min()])
        for m_,l in b.parts.items(): b.parts[m_]=[(V-off,N,F) for V,N,F in l]
        allV=allV-off
        write_glb(os.path.join(out,name+'.glb'),name,b.merged(),{m_:dict(NILUFER_MATS[m_],rough=0.85,metal=0.0) for m_ in b.parts})
        rep[name]=dict(aciklama=desc,ucgen=b.tris(),boyut_m=(allV.max(0)-allV.min(0)).round(3).tolist()); print(name,rep[name])
    json.dump(rep,open(os.path.join(out,'manifest.json'),'w'),ensure_ascii=False,indent=1)
