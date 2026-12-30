import sys; sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3')
import importlib, bo3; importlib.reload(bo3)
import unreal
for lab in ['Landscape2', 'Landscape3', 'Ag_Zemin_2_-1', 'Landscape']:
    for e in bo3.LS[lab].get_edit_layers_bp():
        d = {}
        for p in ('alpha_of_type_heightmap', 'weightmap_alpha', 'heightmap_alpha', 'alpha', 'visible', 'locked', 'blend_mode'):
            try: d[p] = e.get_editor_property(p)
            except Exception: pass
        print(lab, e.get_name_bp(), type(e).__name__, d)
print([m for m in dir(e) if 'alpha' in m.lower() or 'blend' in m.lower()])
