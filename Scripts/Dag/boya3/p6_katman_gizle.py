# usage: arg file p6_arg.txt "label|idx|0/1"
import sys; sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3')
import importlib, bo3; importlib.reload(bo3)
import unreal
lab, idx, vis = open(bo3.B3 + '/p6_arg.txt').read().strip().split('|')
L = bo3.LS[lab]; e = L.get_edit_layers_bp()[int(idx)]
print('before', e.get_name_bp(), e.get_editor_property('visible') if True else None)
e.set_editor_property('visible', vis == '1')
L.force_layers_full_update()
print('after', e.get_editor_property('visible'))
