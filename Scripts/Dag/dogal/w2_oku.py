import sys; sys.path.insert(0, 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BalastV2')
import importlib, v3_ortak as o; importlib.reload(o)
DD = 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/dogal/sonra'
for lab in ('Landscape3', 'Ag_Zemin_2_-1', 'Ag_Zemin_2_0', 'Landscape4', 'Landscape', 'DagCevresi_03_01', 'DagCevresi_04_01', 'DagCevresi_05_02', 'DagCevresi_05_03', 'DagCevresi_04_04'):
    for _ in range(2): o.export_weights(o.LS[lab], DD, o.key(lab))
    print('READ', lab)
