# v3/yaz_arg.json: {"tx": "transaction name or empty", "jobs": [[label, layer, edit_layer_idx, png], ...]}
import sys; sys.path.insert(0, 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BalastV2')
import importlib, v3_ortak as o; importlib.reload(o)
import unreal as u
a = o.arg('yaz_arg.json')
def run():
    for lab, name, idx, png in a['jobs']:
        L = o.LS[lab]
        en = str(L.get_edit_layers_bp()[idx].get_name_bp())
        ok = o.write_png_layer(L, png, name, idx)
        print('WRITE', lab, name, idx, en, ok)
if a.get('tx'):
    with u.ScopedEditorTransaction(a['tx']):
        run()
else:
    run()
