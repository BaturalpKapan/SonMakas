# dogal: write GrassMedium PNGs into the existing GrassMedium target layer (jobs in yaz_arg.json), then export merged weights for verification
import sys; sys.path.insert(0, 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BalastV2')
import importlib, v3_ortak as o; importlib.reload(o)
import unreal as u, json
DD = 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/dogal'
if u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor(): raise SystemExit('PIE acik')
for lab, name, idx, png in json.load(open(DD + '/yaz_arg.json')):
    L = o.LS[lab]; en = str(L.get_edit_layers_bp()[idx].get_name_bp())
    print('WRITE', lab, name, idx, en, o.write_png_layer(L, png, name, idx))
