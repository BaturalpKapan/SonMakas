import numpy as np, json
from dk import load
FA=load('L3_F0'); FB=load('AgZemin_F0'); DA=load('L3_D0'); DB=load('AgZemin_D0')
np.save('dikis_L3_DAG_once.npy', DA.astype(np.uint16)); np.save('dikis_AgZemin_dag_once.npy', DB.astype(np.uint16))
np.save('dikis_L3_F_once.npy', FA.astype(np.uint16)); np.save('dikis_AgZemin_F_once.npy', FB.astype(np.uint16))
try:
    from PIL import Image
    for n,a in [('dikis_L3_DAG_once.png',DA),('dikis_AgZemin_dag_once.png',DB)]:
        Image.fromarray(a.astype(np.uint16)).save(n)  # 16-bit grayscale PNG, row=Y index, col=X index
    print('PNG ok')
except Exception as e: print('PNG fail', e)
A=FA[:,504].astype(float); B=FB[:,0].astype(float)
d=(B-A)*100/128
# sanity vs dikis_olcum.json
m=json.load(open('dikis_olcum.json'))['rows']
err=[]
for r in m:
    y=r[0]; j=int(round((y+75605.863612)/100))
    if abs((y+75605.863612)/100-j)<0.1 and r[5] is not None: err.append(abs(d[j]-r[5]))
print('sanity rows', len(err), 'max |diff| cm', max(err) if err else None)
print('edge max |B-A| cm', np.abs(d).max(), 'rows !=', (A!=B).sum())
t=(A+B)/2; cA=t-A; cB=t-B
BL=30
nA=FA.astype(float).copy(); nB=FB.astype(float).copy()
for k in range(BL+1):
    s=min(max(k/BL,0),1); w=1-s*s*(3-2*s)
    nA[:,504-k]+=cA*w; nB[:,k]+=cB*w
nA=np.clip(np.round(nA),0,65535).astype(np.int64); nB=np.clip(np.round(nB),0,65535).astype(np.int64)
dA=nA-FA; dB=nB-FB
newDA=DA+dA; newDB=DB+dB
assert newDA.min()>=0 and newDA.max()<=65535 and newDB.min()>=0 and newDB.max()<=65535
print('changed cols L3', sorted(set(np.nonzero(dA)[1].tolist()))[:3], '..', sorted(set(np.nonzero(dA)[1].tolist()))[-1:], 'px', (dA!=0).sum())
print('changed cols Ag', sorted(set(np.nonzero(dB)[1].tolist()))[:1], '..', sorted(set(np.nonzero(dB)[1].tolist()))[-3:], 'px', (dB!=0).sum())
eq=(A==B); print('rows A==B untouched', (dA[eq]==0).all() and (dB[eq]==0).all())
print('new edge max |B-A|', np.abs(nB[:,0]-nA[:,504]).max())
# slope (cm per m along X), seam-crossing combined profile
def slopes(a,b):
    P=np.concatenate([a[:,474:505], b[:,1:32]],axis=1).astype(float)*100/128
    return np.diff(P,axis=1)/1.0
s0=slopes(FA,FB); s1=slopes(nA,nB)
print('max |slope| before cm/m', np.abs(s0).max(), 'after', np.abs(s1).max(), 'max |change|', np.abs(s1-s0).max())
print('max |slope| at seam step before', np.abs(s0[:,30]).max(), 'after', np.abs(s1[:,30]).max())
print('max layer change cm L3', np.abs(dA).max()*100/128, 'Ag', np.abs(dB).max()*100/128)
np.save('dikis_tmp/L3_DAG_yeni.npy', newDA.astype(np.uint16)); np.save('dikis_tmp/AgZemin_dag_yeni.npy', newDB.astype(np.uint16))
np.save('dikis_tmp/L3_F_hedef.npy', nA.astype(np.uint16)); np.save('dikis_tmp/AgZemin_F_hedef.npy', nB.astype(np.uint16))
