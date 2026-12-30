import sys; sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3')
import importlib, bo3; importlib.reload(bo3)
import unreal, os, time, json, shutil
D = open(bo3.B3 + '/yedek_yolu.txt').read().strip()
os.makedirs(D, exist_ok=True)
json.dump(bo3.ALL, open(D + '/katman_sirasi.json', 'w'))
info = {}
for lab, L in bo3.LS.items():
    k = bo3.key(lab)
    bo3.export_all(L, D, k)
    bo3.export_height(L, '%s/%s_height_be16.bin' % (D, k))
    t = L.get_actor_transform().translation
    info[lab] = dict(key=k, x=t.x, y=t.y, z=t.z, edit_layers=[str(e.get_name_bp()) for e in L.get_edit_layers_bp()],
                     targets=sorted(str(n) for n in L.get_editor_property('target_layers').keys()))
    print('done', lab)
json.dump(info, open(D + '/landscapes.json', 'w'), indent=1)
