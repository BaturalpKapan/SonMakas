import numpy as np
from PIL import Image
nA = np.load('dikis_tmp/L3_F_hedef2.npy').astype(np.int64); nB = np.load('dikis_tmp/AgZemin_F_hedef2.npy').astype(np.int64)
Fb = np.load('dikis_AgZemin_F_once.npy').astype(np.int64); Db = np.load('dikis_AgZemin_dag_once.npy').astype(np.int64)
f = (-75610 + 75605.863612) / 100  # Ag row r sits at L3 index r+f (f<0)
print('f', f)
s = nA[:, 504].astype(float)
interp = s.copy(); interp[1:] = s[1:] + (s[:-1] - s[1:]) * (-f)
new0 = np.round(interp).astype(np.int64)
rows = np.arange(505)
alongslope = np.abs(np.diff(s)) / 128.0  # m per m
print('outside band (rows<237 or >476) max along-seam slope m/m', max(alongslope[:236].max(), alongslope[477:].max()), 'inside', alongslope[236:477].max())
band = (rows >= 237) & (rows <= 476)
nB2 = nB.copy(); nB2[band, 0] = new0[band]
print('changed seam px', (nB2[:, 0] != nB[:, 0]).sum(), 'max delta cm', np.abs(nB2[:, 0] - nB[:, 0]).max() * 100 / 128)
# predicted gap: Ag vertex vs L3 polyline at same Y
gap_before = np.abs(nB[1:, 0] - interp[1:]).max() * 100 / 128; gap_after = np.abs(nB2[1:, 0] - interp[1:])[band[1:]].max() * 100 / 128
print('max vertical gap at Ag vertices cm before', round(gap_before, 2), 'after', round(gap_after, 2))
newDb = Db + (nB2 - Fb); assert newDb.min() >= 0 and newDb.max() <= 65535
np.save('dikis_tmp/AgZemin_F_hedef3.npy', nB2.astype(np.uint16)); np.save('dikis_tmp/AgZemin_dag_yeni3.npy', newDb.astype(np.uint16))
a = newDb; rgba = np.zeros((505, 505, 4), np.uint8); rgba[..., 0] = a >> 8; rgba[..., 1] = a & 255; rgba[..., 3] = 255
Image.fromarray(rgba, 'RGBA').save('dikis_tmp/AgZemin_dag_yeni3_rg.png'); open('dikis_tmp/AgZemin_dag_yeni3.be16', 'wb').write(a.astype('>u2').tobytes())
