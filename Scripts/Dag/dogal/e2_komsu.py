import sys; sys.path.insert(0, 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BalastV2')
import importlib, v3_ortak as o; importlib.reload(o)
import unreal as u
D = open('C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/dogal/yedek_yolu.txt').read().strip()
for lab in ('DagCevresi_03_01', 'DagCevresi_04_01', 'DagCevresi_05_02', 'DagCevresi_05_03', 'DagCevresi_04_04'):
    L = o.LS[lab]
    for _ in range(2): o.export_weights(L, D, o.key(lab))
    tl = []
    try: tl = [str(k) for k in L.get_editor_property('target_layers').keys()]
    except Exception as e: tl = ['ERR %s' % e]
    print('W', lab, tl)
