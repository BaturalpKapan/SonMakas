# dogal: world grid helpers (system python). 4x4 cells of 505 verts, shared edges; row=j (y), col=i (x)
import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
D = open('C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/dogal/yedek_yolu.txt').read().strip()
B3 = 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3'
N = 505; NW = 4*504 + 1; X0W, Y0W = -75230.0, -126010.0
INFO = {k: v for k, v in json.load(open(D + '/landscapes.json')).items() if not k.startswith('DagC')}
L = json.load(open(D + '/katman_sirasi.json')); GM = L.index('GrassMedium')
XS = [-75230, -24830, 25570, 75970]; YS = [-126010, -75610, -25210, 25190]
def cell(lab):
    i = INFO[lab]; return min(range(4), key=lambda c: abs(XS[c]-i['x'])), min(range(4), key=lambda c: abs(YS[c]-i['y']))
CELLS = {lab: cell(lab) for lab in INFO}
def sl(c): return (slice(c[1]*504, c[1]*504+505), slice(c[0]*504, c[0]*504+505))
def W(k, d=D):
    ch = []
    for b in range(4):
        a = np.array(Image.open('%s/%s_w%d.png' % (d, k, b))); ch += [a[..., i] for i in range(4)]
    return np.stack(ch[:14]).astype(np.float32)
def Hk(k): return (np.fromfile('%s/%s_h.bin' % (D, k), '>u2').reshape(N, N).astype(np.float32) - 32768) / 128.0
def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def world_layers():
    WL = np.zeros((14, NW, NW), np.float32); have = np.zeros((NW, NW), bool)
    for lab, c in CELLS.items():
        WL[(slice(None),) + sl(c)] = W(INFO[lab]['key']); have[sl(c)] = True
    return WL, have
