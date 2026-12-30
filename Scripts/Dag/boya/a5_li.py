import sys
sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya')
import importlib, bo; importlib.reload(bo)
import unreal
for n in bo.LAYERS:
    li = unreal.load_asset('/Game/Maps/TrainStatiton_Halka_sharedassets/%s_LayerInfo' % n)
    d = {}
    for p in ['blend_method', 'no_weight_blend', 'b_no_weight_blend', 'layer_name']:
        try: d[p] = li.get_editor_property(p)
        except Exception as e: pass
    print(n, d)
print([x for x in dir(li) if not x.startswith('_')][:80])
L = bo.LS['Landscape3']
tl = L.get_editor_property('target_layers')
k = list(tl.keys())[0]; v = tl[k]; print(k, v, [x for x in dir(v) if not x.startswith('_')])
