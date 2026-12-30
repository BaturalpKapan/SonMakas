# dogal: backup/export all landscape weights (14 layers, merged) + heights + transforms into the dogal_ backup dir
import sys; sys.path.insert(0, 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BalastV2')
import importlib, v3_ortak as o; importlib.reload(o)
import unreal as u, json
D = open('C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/dogal/yedek_yolu.txt').read().strip()
info = {}
for lab, L in o.LS.items():
    t = L.get_actor_transform()
    comps = L.get_components_by_class(u.LandscapeComponent)
    info[lab] = {'key': o.key(lab), 'x': t.translation.x, 'y': t.translation.y, 'z': t.translation.z, 'sx': t.scale3d.x, 'sy': t.scale3d.y, 'sz': t.scale3d.z,
                 'yaw': t.rotation.rotator().yaw, 'ncomp': len(comps), 'edit_layers': [str(e.get_name_bp()) for e in L.get_edit_layers_bp()]}
json.dump(info, open(D + '/landscapes.json', 'w'), indent=1)
json.dump(o.LAYERS, open(D + '/katman_sirasi.json', 'w'))
for lab in o.RAY:
    L = o.LS[lab]; k = o.key(lab)
    for _ in range(2): o.export_weights(L, D, k)
    print('W', lab)
for lab in ('Landscape3', 'Ag_Zemin_2_-1', 'Ag_Zemin_2_0'):
    o.export_height(o.LS[lab], '%s/%s_h.bin' % (D, o.key(lab))); print('H', lab)
print('E1 BITTI', D)
