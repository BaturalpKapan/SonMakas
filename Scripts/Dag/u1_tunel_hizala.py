# SonMakas - P4 tuneli: agizlari ve tup parcalarini Baglanti_R_P4 spline'ina tam hizalar.
# Once harita kaydedilir + yedeklenir, dokunulacak aktorlerin transformlari JSON'a dokulur.
import unreal, math, json, os, shutil, time
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/'
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
TUP_MESH = 'SM_Tunel_Tup_6m.SM_Tunel_Tup_6m'; AGZI_MESH = 'SM_Tunel_Agzi.SM_Tunel_Agzi'; IST_MESH = 'SM_IstinatDuvari_Tas_6m.SM_IstinatDuvari_Tas_6m'
D_GUNEY = 35639.25; D_KUZEY = 43304.99; STUB = 120.0; L = 600.0
FOLDER = 'Dag/02_Tunel'

# 0) kaydet + yedek
print('SAVED', les.save_current_level())
proj = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
src = os.path.join(proj, 'Content', 'Maps', 'TrainStatiton_Halka.umap')
dd = os.path.join(proj, 'Saved', 'DagYedek'); os.makedirs(dd, exist_ok=True)
dst = os.path.join(dd, 'TrainStatiton_Halka_%s_tunel_duzeltme_once.umap' % time.strftime('%Y%m%d_%H%M%S'))
shutil.copy2(src, dst); print('BACKUP', dst, os.path.getsize(dst))

def mesh_of(a):
    if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh:
        return a.static_mesh_component.static_mesh.get_path_name()
    return ''
acts = sub.get_all_level_actors()
tubes = [a for a in acts if mesh_of(a).endswith(TUP_MESH)]
portals = [a for a in acts if mesh_of(a).endswith(AGZI_MESH)]
ist = [a for a in acts if mesh_of(a).endswith(IST_MESH)]
lamps = [a for a in acts if a.get_actor_label().startswith(('DAG_TunelLamba_', 'DAG_TunelIsik_'))]
dump = []
for a in tubes + portals + ist + lamps:
    l = a.get_actor_location(); r = a.get_actor_rotation(); s = a.get_actor_scale3d()
    dump.append({'label': a.get_actor_label(), 'path': a.get_path_name(), 'mesh': mesh_of(a), 'folder': str(a.get_folder_path()),
                 'loc': [l.x, l.y, l.z], 'rot_pyr': [r.pitch, r.yaw, r.roll], 'scale': [s.x, s.y, s.z]})
json.dump(dump, open(D + 'tunel_duzeltme_once.json', 'w'), indent=1)
print('DUMP', len(dump))

spl = [a for a in acts if a.get_actor_label() == 'Baglanti_R_P4'][0].get_components_by_class(unreal.SplineComponent)[0]
W = unreal.SplineCoordinateSpace.WORLD
def P(d):
    v = spl.get_location_at_distance_along_spline(d, W); return unreal.Vector(v.x, v.y, 0.0)
def tyaw(d):
    t = spl.get_tangent_at_distance_along_spline(d, W); return math.degrees(math.atan2(t.y, t.x))
def dist_at(p):
    return spl.get_distance_along_spline_at_spline_input_key(spl.find_input_key_closest_to_world_location(p))

with unreal.ScopedEditorTransaction('SonMakas tunel hizalama') as tr:
    # 1) agizlar
    pd = sorted(portals, key=lambda p: dist_at(p.get_actor_location()))
    assert len(pd) == 2, len(pd)
    for p, d, yaw, lab in [(pd[0], D_GUNEY, tyaw(D_GUNEY), 'DAG_Tunel_Agzi_Guney'), (pd[-1], D_KUZEY, tyaw(D_KUZEY) + 180.0, 'DAG_Tunel_Agzi_Kuzey')]:
        p.modify()
        p.set_actor_location_and_rotation(P(d), unreal.Rotator(roll=0, pitch=0, yaw=yaw), False, False)
        p.set_actor_label(lab); p.set_folder_path(FOLDER)
        print('AGIZ', lab, 'd=%.1f' % d, p.get_actor_location(), 'yaw=%.2f' % yaw)
    # 2) tup parcalari
    a0 = D_GUNEY + STUB; a1 = D_KUZEY - STUB
    n = int(math.ceil((a1 - a0) / L - 1e-6))
    starts = [a0 + L * i for i in range(n)]
    starts[-1] = a1 - L   # son parca kuzey agzi koçanina tam dayansin (disari tasmasin); onceki parcayla icte ust uste biner
    print('TUP_PLAN', 'aralik %.1f cm' % (a1 - a0), 'parca', n, 'son parca bindirme %.1f cm' % (starts[-2] + L - starts[-1]))
    ts = sorted(tubes, key=lambda t: dist_at(t.get_actor_location()))
    # birebir ust uste duran kopyalari ele (ayni yer < 50 cm)
    keep, dup = [], []
    for t in ts:
        if any((t.get_actor_location() - k.get_actor_location()).length() < 50 for k in keep): dup.append(t)
        else: keep.append(t)
    while len(keep) > n: dup.append(keep.pop())
    for t in dup:
        print('SIL_TUP', t.get_actor_label(), t.get_actor_location()); sub.destroy_actor(t)
    mesh = unreal.load_asset('/Game/Cevre/Dag/Tunel/SM_Tunel_Tup_6m/StaticMeshes/SM_Tunel_Tup_6m')
    while len(keep) < n:
        keep.append(sub.spawn_actor_from_object(mesh, P(starts[len(keep)]), unreal.Rotator(0, 0, 0))); print('YENI_TUP')
    for i, (t, s) in enumerate(zip(keep, starts)):
        a = P(s); b = P(s + L)
        yaw = math.degrees(math.atan2(b.y - a.y, b.x - a.x))  # kiris yonu: her iki uc da spline uzerinde
        t.modify()
        t.set_actor_location_and_rotation(a, unreal.Rotator(roll=0, pitch=0, yaw=yaw), False, False)
        t.set_actor_scale3d(unreal.Vector(1, 1, 1))
        t.set_actor_label('DAG_Tunel_Tup_%02d' % (i + 1)); t.set_folder_path(FOLDER)
        print('TUP', i + 1, 'd=%.1f..%.1f' % (s, s + L), 'yaw=%.2f tanjant=%.2f' % (yaw, tyaw(s)))
    # 3) tupun ustundeki basibos istinat duvari
    for a in ist:
        l = a.get_actor_location(); r = a.get_actor_rotation()
        if math.hypot(l.x - 86890, l.y + 35420) < 300 and abs(l.z - 840) < 100 and abs(abs(r.roll) - 90) < 5:
            print('SIL_ISTINAT', a.get_actor_label(), l, r); sub.destroy_actor(a)
print('TUP_SAYI', len([a for a in sub.get_all_level_actors() if mesh_of(a).endswith(TUP_MESH)]))
