# v3/vis_arg.json: [[label, edit_layer_idx, visible(0/1)], ...]
import sys; sys.path.insert(0, 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BalastV2')
import importlib, v3_ortak as o; importlib.reload(o)
touched = set()
for lab, idx, vis in o.arg('vis_arg.json'):
    e = o.LS[lab].get_edit_layers_bp()[idx]
    e.set_editor_property('visible', bool(vis)); touched.add(lab)
    print('VIS', lab, idx, e.get_name_bp(), e.get_editor_property('visible'))
for lab in touched: o.LS[lab].force_layers_full_update()
