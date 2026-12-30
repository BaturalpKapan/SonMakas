# v3/export_arg.json: {"dir": "...", "labels": [...], "height": true/false}
import sys; sys.path.insert(0, 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BalastV2')
import importlib, v3_ortak as o; importlib.reload(o)
a = o.arg('export_arg.json')
for lab in a['labels']:
    L = o.LS[lab]; k = o.key(lab)
    for _ in range(2): o.export_weights(L, a['dir'], k)
    if a.get('height'): o.export_height(L, '%s/%s_h.bin' % (a['dir'], k))
    print('EXPORTED', lab)
