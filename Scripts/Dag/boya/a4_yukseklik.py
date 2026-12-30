import sys
sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya')
import importlib, bo; importlib.reload(bo)
D = open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya/yedek_yolu.txt').read().strip()
for lab, key in [('Landscape3', 'L3'), ('Ag_Zemin_2_-1', 'AgZemin')]:
    bo.export_height(bo.LS[lab], D + '/%s_height_be16.bin' % key)
    print('ok', lab)
