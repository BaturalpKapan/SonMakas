import sys; sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3')
import importlib, bo3; importlib.reload(bo3)
import json
need = {}
for lab, name, idx, p in json.load(open(bo3.B3 + '/yaz_arg_B.json')): need.setdefault(lab, set()).add(name)
ok = True
for lab, names in need.items():
    tl = {str(k): v.get_editor_property('layer_info_obj') for k, v in bo3.LS[lab].get_editor_property('target_layers').items()}
    miss = sorted(n for n in names if tl.get(n) is None)
    print(lab, 'MISSING' if miss else 'ok', miss)
    ok &= not miss
print('ALL_OK', ok)
