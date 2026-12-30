# SonMakas — gol cevresi donatilari: iskele, bank, piknik masasi, cardak, yon tabelasi,
# bilgi panosu, sokak lambasi, alcak yol lambasi.  Kullanim: python cevre_uret.py <cikis>
# Stil rehberi: dokusuz duz renkli PBR, pahli kenarlar, metre, Y-up GLB, tek mesh.
import numpy as np, json, struct, sys, os, math, itertools

# ---------------- malzemeler (linear) — stil rehberi paletinden ----------------
MATS = {
 'Ahsap_Koyu':  dict(color=[0.125,0.060,0.037]),
 'Tahta1':      dict(color=[0.191,0.093,0.053]),
 'Tahta2':      dict(color=[0.216,0.109,0.063]),
 'Tahta3':      dict(color=[0.171,0.080,0.048]),
 'Seat':        dict(color=[0.301,0.144,0.061]),
 'Dokum_Yesil': dict(color=[0.091,0.144,0.100], metal=0.25, rough=0.6),
 'Demir':       dict(color=[0.053,0.067,0.056], metal=0.3,  rough=0.65),
 'Pirinc':      dict(color=[0.503,0.332,0.130], metal=0.5,  rough=0.45),
 'Stone':       dict(color=[0.246,0.212,0.168]),
 'LightStone':  dict(color=[0.552,0.423,0.279]),
 'Kiremit1':    dict(color=[0.407,0.112,0.067]),
 'Kiremit2':    dict(color=[0.402,0.105,0.060]),
 'Kiremit3':    dict(color=[0.456,0.138,0.080]),
 'Kiremit4':    dict(color=[0.366,0.095,0.060]),
 'Mahya':       dict(color=[0.521,0.175,0.098]),
 'Zinc':        dict(color=[0.178,0.235,0.198], metal=0.18, rough=0.74),
 'Sign':        dict(color=[0.030,0.070,0.065]),
 'Letter':      dict(color=[0.905,0.784,0.539]),
 'Gol_Su':      dict(color=[0.060,0.120,0.130]),
 'Fener':       dict(color=[1.0,0.753,0.366], rough=0.25, emis=[1.0,0.753,0.366], strength=6.0),
}
TILES = ['Kiremit1','Kiremit2','Kiremit3','Kiremit4']
PLANKS = ['Tahta1','Tahta2','Tahta3']

class Builder:
    def __init__(s): s.parts = {}
    def add(s, mat, V, F, N):
        s.parts.setdefault(mat, []).append((np.asarray(V,float), np.asarray(N,float), np.asarray(F,np.int64)))
    def merged(s):
        out={}
        for m,l in s.parts.items():
            o=0; vs=[];ns=[];fs=[]
            for V,N,F in l: vs.append(V); ns.append(N); fs.append(F+o); o+=len(V)
            out[m]=(np.vstack(vs),np.vstack(ns),np.vstack(fs))
        return out
    def tris(s): return sum(len(F) for l in s.parts.values() for _,_,F in l)
    def bounds(s):
        A=np.vstack([V for l in s.parts.values() for V,_,_ in l]); return A.min(0),A.max(0)

# ---------------- dis bukey kabuk (convex hull) -> keskin/yumusak normal gruplari ----------------
_TRI_CACHE = {}
def hull(b, mat, P, smooth=50):
    P=np.asarray(P,float); n=len(P)
    if n not in _TRI_CACHE: _TRI_CACHE[n]=np.array(list(itertools.combinations(range(n),3)))
    T=_TRI_CACHE[n]; A=P[T[:,0]]; nrm=np.cross(P[T[:,1]]-A,P[T[:,2]]-A); ln=np.linalg.norm(nrm,axis=1)
    ok=ln>1e-10*max(1,np.ptp(P)**2); T=T[ok]; nrm=nrm[ok]/ln[ok,None]; A=A[ok]
    side=np.einsum('tk,tpk->tp',nrm,P[None,:,:]-A[:,None,:])
    tol=1e-7*max(1,np.ptp(P))
    pos=(side>tol).any(1); neg=(side<-tol).any(1)
    face=~(pos&neg); T=T[face]; nrm=nrm[face]; side=side[face]
    nrm=np.where((side.sum(1)>0)[:,None],-nrm,nrm)      # disari bakan normal
    planes={}
    for t,nv in zip(T,nrm):
        key=tuple(np.round(np.append(nv,nv@P[t[0]]),4))
        planes.setdefault(key,(nv,set()))[1].update(t.tolist())
    V=[];F=[]
    cen=P.mean(0)
    for nv,idx in planes.values():
        idx=list(idx); Q=P[idx]; c=Q.mean(0)
        u=Q[0]-c; u-=nv*(u@nv); u/=np.linalg.norm(u)+1e-12; w=np.cross(nv,u)
        ang=np.arctan2((Q-c)@w,(Q-c)@u); order=np.argsort(ang); Q=Q[order]
        o=len(V); V.extend(Q.tolist())
        for k in range(1,len(Q)-1): F.append([o,o+k,o+k+1])
    V=np.array(V); F=np.array(F)
    fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); fc=V[F].mean(1)
    flip=((fc-cen)*fn).sum(1)<0; F[flip]=F[flip][:,::-1]
    # normaller: ayni konumdaki vertexler arasinda acisi < smooth olan yuzleri yumusat
    fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); fu=fn/(np.linalg.norm(fn,axis=1,keepdims=True)+1e-12)
    Vs=V[F.ravel()]; Fs=np.arange(len(Vs)).reshape(-1,3)
    key=np.round(Vs,6); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel()
    fid=np.repeat(np.arange(len(F)),3); N=np.zeros_like(Vs); cosT=math.cos(math.radians(smooth))
    groups={}
    for i,g in enumerate(inv): groups.setdefault(g,[]).append(i)
    for g,ids in groups.items():
        fs=fid[ids]
        for i in ids:
            m=fu[fs]@fu[fid[i]]>cosT; nn=fn[fs[m]].sum(0); N[i]=nn/(np.linalg.norm(nn)+1e-12)
    b.add(mat,Vs,Fs,N)

def R(axis, deg):
    a=math.radians(deg); c,s=math.cos(a),math.sin(a)
    if axis=='x': return np.array([[1,0,0],[0,c,-s],[0,s,c]])
    if axis=='y': return np.array([[c,0,s],[0,1,0],[-s,0,c]])
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])

def box(b, mat, c, size, bev=0.01, rot=np.eye(3), smooth=50):
    """Pahli kutu. c merkez, size tam boyut."""
    hx,hy,hz=np.array(size)/2; e=min(bev,hx*0.45,hy*0.45,hz*0.45); P=[]
    for sx in (-1,1):
        for sy in (-1,1):
            for sz in (-1,1):
                P += [[sx*hx,sy*(hy-e),sz*(hz-e)],[sx*(hx-e),sy*hy,sz*(hz-e)],[sx*(hx-e),sy*(hy-e),sz*hz]]
    hull(b,mat,np.array(P)@np.asarray(rot).T+np.array(c),smooth)

def beam(b, mat, p0, p1, w, h, bev=0.008, roll=0.0):
    """p0->p1 arasinda dikdortgen kesitli kiris (w genislik, h yukseklik)."""
    p0=np.array(p0,float); p1=np.array(p1,float); d=p1-p0; L=np.linalg.norm(d); x=d/L
    up=np.array([0,0,1.]) if abs(x[2])<0.95 else np.array([1.,0,0])
    y=np.cross(up,x); y/=np.linalg.norm(y); z=np.cross(x,y)
    M=np.stack([x,y,z],1)@R('x',roll); box(b,mat,(p0+p1)/2,(L,w,h),bev,M)

def cyl(b, mat, p0, p1, r0, r1=None, seg=10, smooth=50):
    r1=r0 if r1 is None else r1; p0=np.array(p0,float); p1=np.array(p1,float); d=p1-p0; x=d/np.linalg.norm(d)
    up=np.array([0,0,1.]) if abs(x[2])<0.95 else np.array([1.,0,0]); u=np.cross(up,x); u/=np.linalg.norm(u); w=np.cross(x,u)
    th=np.linspace(0,2*np.pi,seg,endpoint=False)+np.pi/seg
    ring=lambda p,r:[p+r*(math.cos(t)*u+math.sin(t)*w) for t in th]
    P=ring(p0,r0)+(ring(p1,r1) if r1>1e-5 else [p1])
    hull(b,mat,np.array(P),smooth)

# ---------------- GLB yazici (emissive destekli) ----------------
def write_glb(path, name, b):
    parts=b.merged(); bin_=bytearray(); views=[]; accs=[]; prims=[]; mats=[]; ext=False
    def push(arr,target):
        nonlocal bin_
        while len(bin_)%4: bin_+=b'\0'
        off=len(bin_); bin_+=arr.tobytes(); views.append({'buffer':0,'byteOffset':off,'byteLength':arr.nbytes,'target':target}); return len(views)-1
    for m,(V,N,F) in parts.items():
        Vg=np.stack([V[:,0],V[:,2],-V[:,1]],1).astype(np.float32); Ng=np.stack([N[:,0],N[:,2],-N[:,1]],1).astype(np.float32)
        a={}
        iv=push(Vg,34962); accs.append({'bufferView':iv,'componentType':5126,'count':len(Vg),'type':'VEC3','min':Vg.min(0).tolist(),'max':Vg.max(0).tolist()}); a['POSITION']=len(accs)-1
        iv=push(Ng,34962); accs.append({'bufferView':iv,'componentType':5126,'count':len(Ng),'type':'VEC3'}); a['NORMAL']=len(accs)-1
        I=F.astype(np.uint32).ravel(); iv=push(I,34963); accs.append({'bufferView':iv,'componentType':5125,'count':len(I),'type':'SCALAR'})
        md=MATS[m]; mt={'name':m,'pbrMetallicRoughness':{'baseColorFactor':md['color']+[1.0],'metallicFactor':md.get('metal',0.0),'roughnessFactor':md.get('rough',0.9)}}
        if 'emis' in md:
            mt['emissiveFactor']=md['emis']; mt['extensions']={'KHR_materials_emissive_strength':{'emissiveStrength':md['strength']}}; ext=True
        mats.append(mt); prims.append({'attributes':a,'indices':len(accs)-1,'material':len(mats)-1})
    while len(bin_)%4: bin_+=b'\0'
    g={'asset':{'version':'2.0','generator':'SonMakas cevre_uret.py'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':name,'mesh':0}],
       'meshes':[{'name':name,'primitives':prims}],'materials':mats,'accessors':accs,'bufferViews':views,'buffers':[{'byteLength':len(bin_)}]}
    if ext: g['extensionsUsed']=['KHR_materials_emissive_strength']
    js=json.dumps(g,separators=(',',':')).encode()
    while len(js)%4: js+=b' '
    with open(path,'wb') as f:
        f.write(struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(bin_))); f.write(struct.pack('<II',len(js),0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II',len(bin_),0x004E4942)); f.write(bin_)

