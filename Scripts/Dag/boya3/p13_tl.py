import sys; sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3')
import importlib, bo3; importlib.reload(bo3)
for lab, L in bo3.LS.items():
    if lab in ('Landscape3', 'Ag_Zemin_2_-1'): continue
    tl = {str(k): (v.get_editor_property('layer_info_obj').get_path_name() if v.get_editor_property('layer_info_obj') else None) for k, v in L.get_editor_property('target_layers').items()}
    print('TL', lab, {k: (v.split('/')[-2] + '/' + v.split('.')[-1] if v else None) for k, v in tl.items()})
