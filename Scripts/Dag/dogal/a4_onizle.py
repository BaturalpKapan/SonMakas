from o_ortak import *
WL, have = world_layers()
m = np.load(B3 + '/B_maske.npz')
g = WL[GM]
r = (slice(1*504, 3*504+1), slice(2*504, 4*504+1))   # cells cx2..3, cy1..2 (L3, Ag2_-1, L4, Ag2_0)
rgb = np.stack([g*0.25+40, g*0.7+40, g*0.2+30], -1)
for k, col in [('track', (220, 0, 0)), ('tun', (60, 120, 255)), ('plat', (255, 255, 255)), ('obj', (255, 0, 255)), ('water', (0, 60, 160))]:
    rgb[m[k]] = col
im = rgb[r][::-1].clip(0, 255).astype(np.uint8)
Image.fromarray(im).save('_once_gm.png')
print(im.shape, 'tun cells:', [lab for lab, c in CELLS.items() if m['tun'][sl(c)].any()])
