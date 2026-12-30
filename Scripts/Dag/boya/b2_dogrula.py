import sys
sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya')
import importlib, bo; importlib.reload(bo)
for lab, key in [('Landscape3', 'L3'), ('Ag_Zemin_2_-1', 'AgZemin')]:
    st = bo.export_layers(bo.LS[lab], r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya/sonra_%s_u8.bin' % key)
    print(lab, {k: v[1] for k, v in st.items()})
