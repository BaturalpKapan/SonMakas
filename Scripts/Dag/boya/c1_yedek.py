import sys, time, os
sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya')
import importlib, bo; importlib.reload(bo)
import unreal
print('DIRTY_MAPS', [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
ts = time.strftime('%Y%m%d_%H%M%S')
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Saved/DagYedek/boya2_' + ts
os.makedirs(D, exist_ok=True)
print('BACKUP', D)
for lab, key in [('Landscape3', 'L3'), ('Ag_Zemin_2_-1', 'AgZemin')]:
    st = bo.export_layers(bo.LS[lab], D + '/%s_weights_u8.bin' % key)
    print(lab, {k: v[1] for k, v in st.items()})
    bo.export_height(bo.LS[lab], D + '/%s_height_be16.bin' % key)
# platform-like actors
for a in bo.acts:
    lab = a.get_actor_label()
    mesh = ''
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        sm = c.get_editor_property('static_mesh')
        if sm: mesh += sm.get_name() + ' '
    if 'eron' in lab or 'eron' in mesh or 'latform' in mesh:
        l = a.get_actor_location()
        print('PLAT', lab, mesh, round(l.x), round(l.y), round(l.z), a.get_actor_rotation().yaw)
open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya/yedek2_yolu.txt', 'w').write(D)
