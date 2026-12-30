import sys; sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3')
import importlib, bo3; importlib.reload(bo3)
import unreal
L = bo3.LS['Landscape2']
for p in ('target_layers_for_fixup', 'target_layers'):
    try: print(p, 'get', L.get_editor_property(p))
    except Exception as ex: print(p, 'get ERR', ex)
li = unreal.load_asset('/Game/Maps/TrainStatiton_Halka_sharedassets/GravelOnSoil_LayerInfo')
tl = L.get_editor_property('target_layers')
try:
    s = unreal.LandscapeTargetLayerSettings(); s.set_editor_property('layer_info_obj', li); print('struct ok', s)
except Exception as ex: print('struct ERR', ex)
print([m for m in dir(unreal) if 'andscape' in m])
