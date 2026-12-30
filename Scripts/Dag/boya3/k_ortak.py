import numpy as np, json
from PIL import Image
D = open('C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3/yedek_yolu.txt').read().strip()
B3 = 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3'
N = 505
ALL = json.load(open(D + '/katman_sirasi.json'))
LAYERS = ALL[:14]
INFO = json.load(open(D + '/landscapes.json'))
def Wd(d, k):
    ch = []
    for b in range((len(ALL) + 3) // 4):
        a = np.array(Image.open('%s/%s_w%d.png' % (d, k, b)))
        ch += [a[..., i] for i in range(4)]
    return np.stack(ch[:len(ALL)]).astype(np.float32)   # (19,N,N) row=j (y), col=i (x)
def W(k): return Wd(D, k)
def H(k): return (np.fromfile('%s/%s_height_be16.bin' % (D, k), '>u2').reshape(N, N).astype(np.float32) - 32768) / 128.0
# grid placement
XS = [-75230, -24830, 25570, 75970]; YS = [-126010, -75610, -25210, 25190]
def cell(lab):
    i = INFO[lab]; cx = min(range(4), key=lambda c: abs(XS[c] - i['x'])); cy = min(range(4), key=lambda c: abs(YS[c] - i['y'])); return cx, cy
