# restores boya3 changes from the backup (see GERI_AL.txt). Part B jobs only matter if the target layers exist.
import sys; sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3')
import importlib, bo3; importlib.reload(bo3)
import json
for lab, name, idx, png in json.load(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Saved/DagYedek/boya3_20261202_162054/geri_al_isler.json')):
    names = [str(n) for n in bo3.LS[lab].get_target_layer_names()]
    if name not in names: print('skip (no target layer)', lab, name); continue
    print('RESTORE', lab, name, idx, bo3.write_png_layer(bo3.LS[lab], png, name, idx))
