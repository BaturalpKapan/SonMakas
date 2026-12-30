# SonMakas — tunel duvar lambasi (kafesli, dokme govde, sicak amber cam). python lamba_uret.py <klasor>
# Pivot: arka plaka ortasi (duvara deger). +X = duvardan disari (tunel ortasina). Z yukari.
import sys, os, math, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cevre_lib as L
from cevre_lib import Builder, box, write_glb
L.MATS.update({
    'KoyuDemir': dict(color=[0.053, 0.067, 0.056], metal=0.3, rough=0.6),
    'Dokum':     dict(color=[0.091, 0.144, 0.100], metal=0.25, rough=0.6),
    'Fener':     dict(color=[1.0, 0.753, 0.366], rough=0.25, emis=[1.0, 0.753, 0.366], strength=8.0),
})
def lamba():
    b = Builder()
    box(b, 'KoyuDemir', (0.015, 0, 0), (0.03, 0.22, 0.32), 0.008)                 # duvar plakasi
    for z in (-0.11, 0.11):
        L.cyl(b, 'KoyuDemir', (0.03, 0, z), (0.034, 0, z), 0.018, seg=8)        # civata baslari
    L.cyl(b, 'Dokum', (0.03, 0, 0.06), (0.22, 0, 0.06), 0.025, seg=8)            # kol
    c = np.array([0.30, 0, 0.0])
    L.cyl(b, 'Dokum', c + [0, 0, 0.11], c + [0, 0, 0.17], 0.11, 0.06, seg=12)   # sapka
    L.cyl(b, 'Dokum', c + [0, 0, 0.095], c + [0, 0, 0.115], 0.105, seg=12)      # ust bilezik
    L.cyl(b, 'Fener', c + [0, 0, -0.08], c + [0, 0, 0.095], 0.085, seg=12)      # cam
    L.cyl(b, 'Dokum', c + [0, 0, -0.10], c + [0, 0, -0.08], 0.10, seg=12)       # alt bilezik
    L.cyl(b, 'Dokum', c + [0, 0, -0.14], c + [0, 0, -0.10], 0.03, 0.08, seg=10) # alt kapak
    for k in range(6):                                                           # kafes cubuklari
        a = 2 * math.pi * k / 6 + 0.26
        p = c + [0.098 * math.cos(a), 0.098 * math.sin(a), 0]
        L.cyl(b, 'KoyuDemir', p + [0, 0, -0.085], p + [0, 0, 0.1], 0.008, seg=5)
    L.cyl(b, 'Dokum', (0.22, 0, 0.06), c + [0, 0, 0.11], 0.02, seg=6)
    return b
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    b = lamba(); write_glb(os.path.join(out, 'SM_Tunel_Lambasi.glb'), 'SM_Tunel_Lambasi', b)
    lo, hi = b.bounds(); print(b.tris(), lo.round(3), hi.round(3))
    print('Isik merkezi (cm, pivota gore): X=30, Y=0, Z=0')
