import sys; sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3')
import importlib, bo3; importlib.reload(bo3)
for lab, L in bo3.LS.items():
    if lab != 'Ag_Zemin_2_0': 
        print('keep', lab, [(str(e.get_name_bp()), round(e.get_editor_property('weightmap_alpha'), 3)) for e in L.get_edit_layers_bp()]); continue
    e = L.get_edit_layers_bp()[0]
    old = e.get_editor_property('weightmap_alpha')
    e.set_editor_property('weightmap_alpha', 1.0)
    L.force_layers_full_update()
    print('SET', lab, e.get_name_bp(), round(old, 3), '->', e.get_editor_property('weightmap_alpha'))
