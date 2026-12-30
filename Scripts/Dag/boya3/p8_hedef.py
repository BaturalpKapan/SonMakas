# add the 14 M_IstasyonZemini target layers (Halka shared LayerInfos) to landscapes listed in p8_arg.txt (comma separated)
import sys; sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3')
import importlib, bo3; importlib.reload(bo3)
import unreal
labs = [s for s in open(bo3.B3 + '/p8_arg.txt').read().strip().split(',') if s]
P = '/Game/Maps/TrainStatiton_Halka_sharedassets/%s_LayerInfo.%s_LayerInfo'
for lab in labs:
    L = bo3.LS[lab]
    cur = {str(k): v.get_editor_property('layer_info_obj') for k, v in L.get_editor_property('target_layers').items()}
    new = dict(cur)
    for n in bo3.LAYERS:
        if new.get(n) is None:
            new[n] = unreal.load_asset(P % (n, n))
    parts = []
    for k, v in new.items():
        parts.append('("%s",(LayerInfoObj=%s))' % (k, v.get_path_name() if v else 'None'))
    cmd = 'set %s TargetLayers (%s)' % (L.get_path_name(), ','.join(parts))
    print('CMD', cmd[:300], '...')
    unreal.SystemLibrary.execute_console_command(bo3.world, cmd)
    after = {str(k): (v.get_editor_property('layer_info_obj').get_name() if v.get_editor_property('layer_info_obj') else None) for k, v in L.get_editor_property('target_layers').items()}
    print('AFTER', lab, after)
    print('NAMES', [str(n) for n in L.get_target_layer_names()])
