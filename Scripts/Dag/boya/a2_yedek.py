import sys, shutil, time, os
sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya')
import importlib, bo; importlib.reload(bo)
import unreal
ts = '20261202_155250'
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Saved/DagYedek/boya_' + ts

pass #2(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Content/Maps/TrainStatiton_Halka.umap', D)
pass #tree(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Content/Maps/TrainStatiton_Halka_sharedassets', D + '/sharedassets')
print('BACKUP', D)
for lab, key in [('Landscape3', 'L3'), ('Ag_Zemin_2_-1', 'AgZemin')]:
    st = bo.export_layers(bo.LS[lab], D + '/%s_weights_u8.bin' % key)
    print(lab, st)
open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya/yedek_yolu.txt', 'w').write(D)
