import sys; sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3')
import importlib, bo3; importlib.reload(bo3)
import unreal
L = bo3.LS['Landscape2']; L3 = bo3.LS['Landscape3']
print([m for m in dir(L) if any(s in m.lower() for s in ('target', 'layer', 'weight', 'paint'))])
tl = L3.get_editor_property('target_layers')
for k, v in tl.items():
    print('L3', k, v, [ (p, v.get_editor_property(p)) for p in ('layer_info_obj',) ] if hasattr(v, 'get_editor_property') else '')
tl2 = L.get_editor_property('target_layers')
for k, v in tl2.items(): print('L2', k, v.get_editor_property('layer_info_obj'))
print('L', [ (str(k), v.get_editor_property('layer_info_obj')) for k, v in bo3.LS['Landscape'].get_editor_property('target_layers').items()])
print(type(tl), type(v))
