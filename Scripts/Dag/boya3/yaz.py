# import weightmaps from PNGs (R channel). jobs in yaz_arg.json: [[label, layer_name, edit_layer_idx, png_path], ...]
import sys; sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3')
import importlib, bo3; importlib.reload(bo3)
import json
for lab, name, idx, png in json.load(open(bo3.B3 + '/yaz_arg.json')):
    ok = bo3.write_png_layer(bo3.LS[lab], png, name, idx)
    print('IMPORT', lab, name, idx, ok)
