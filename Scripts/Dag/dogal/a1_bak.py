import numpy as np, json
from PIL import Image
D = open('yedek_yolu.txt').read().strip(); N = 505
INFO = json.load(open(D + '/landscapes.json')); L = json.load(open(D + '/katman_sirasi.json'))
def W(k, d=D):
    ch = []
    for b in range(4):
        a = np.array(Image.open('%s/%s_w%d.png' % (d, k, b))); ch += [a[..., i] for i in range(4)]
    return np.stack(ch[:14]).astype(np.float32)
for lab, i in INFO.items():
    if not lab.startswith('DagC'): print('%-16s x %9.1f y %9.1f z %7.1f s %.1f %.1f %.1f yaw %.1f ncomp %d %s' % (lab, i['x'], i['y'], i['z'], i['sx'], i['sy'], i['sz'], i['yaw'], i['ncomp'], i['edit_layers']))
dc = [(lab, round(i['x']), round(i['y']), i['sx'], i['ncomp']) for lab, i in INFO.items() if lab.startswith('DagC')]
print('DagCevresi', sorted(dc)[:30])
GM = L.index('GrassMedium')
V3 = 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BalastV2/v3'
w = W('Ag_Zemin_2_m1'); e0 = W('Ag_Zemin_2_m1', V3 + '/el0'); e1 = W('Ag_Zemin_2_m1', V3 + '/el1')
print('2_-1 grass merged==clip(el0+el1)', bool((np.clip(e0[GM] + e1[GM], 0, 255) == w[GM]).all()), 'diff count', int((np.clip(e0[GM]+e1[GM],0,255) != w[GM]).sum()))
for k in ('Landscape3', 'Ag_Zemin_2_m1', 'Ag_Zemin_2_0', 'Landscape4', 'Landscape'):
    g = W(k)[GM]; print(k, 'grass >0.5: %.3f  >0: %.3f' % ((g > 127).mean(), (g > 0).mean()))
