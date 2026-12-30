"""Tepeden teshis PNG: GravelOnSoil gorunurlugu = prod(1 - diger/255), ray merkezleri kirmizi. 4 px/m."""
import numpy as np, pathlib
from PIL import Image, ImageDraw
from v3_hesap import V, LOC, LAYERS, key, load_w, W
GI = LAYERS.index('GravelOnSoil')
vis = {}
for lab in LOC:
    w = load_w(V / 'sonra', lab).astype(np.float64) / 255.0
    vis[lab] = np.prod(1 - np.delete(w, GI, 0), axis=0)
lines = [v for k, v in sorted(np.load(V / 'lines.npz').items(), key=lambda kv: int(kv[0].split('_')[1]))]
def sample(x, y):
    for lab, (ox, oy) in LOC.items():
        fi = (x - ox) / 100.0; fj = (y - oy) / 100.0
        if 0 <= fi <= 504 and 0 <= fj <= 504:
            i0 = min(int(fi), 503); j0 = min(int(fj), 503); ti = fi - i0; tj = fj - j0; g = vis[lab]
            return (g[j0, i0] * (1 - ti) * (1 - tj) + g[j0, i0 + 1] * ti * (1 - tj) + g[j0 + 1, i0] * (1 - ti) * tj + g[j0 + 1, i0 + 1] * ti * tj)
    return 0.0
def make(name, cx, cy, size=12000.0, ppm=4):
    n = int(size / 100 * ppm); x0, y0 = cx - size / 2, cy - size / 2
    img = np.zeros((n, n))
    for r in range(n):            # image row = +y (north up is -y? keep world y downwards, x right)
        y = y0 + (r + 0.5) * size / n
        for c in range(n):
            img[r, c] = sample(x0 + (c + 0.5) * size / n, y)
    im = Image.fromarray((img * 255).astype(np.uint8)).convert('RGB'); d = ImageDraw.Draw(im)
    for P in lines:
        pts = [((p[0] - x0) / size * n, (p[1] - y0) / size * n) for p in P]
        d.line(pts, fill=(255, 0, 0), width=1)
    p = W / 'shots' / (name + '.png'); im.save(p); print('DIAG', p, im.size, 'mean_vis', round(img.mean(), 3))
make('mask_makas', -18800, -6500)
make('mask_viraj', -13176, -38921)
