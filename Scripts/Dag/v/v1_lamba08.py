# SonMakas - kullanicinin gecici beyaz PointLight'ini sil, kuzey ucuna DAG_TunelLamba_08/Isik_08 ekle (t3 ile ayni mantik)
import unreal, math
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LAMBA = unreal.load_asset('/Game/Cevre/Dag/Tunel/SM_Tunel_Lambasi/StaticMeshes/SM_Tunel_Lambasi')
TUP_MESH = 'SM_Tunel_Tup_6m.SM_Tunel_Tup_6m'
RI = 380.0; Z = 320.0
acts = sub.get_all_level_actors()
for a in acts:
    l = a.get_actor_label()
    if l in ('DAG_TunelLamba_08', 'DAG_TunelIsik_08'): sub.destroy_actor(a)
    elif l == 'PointLight' and isinstance(a, unreal.PointLight) and str(a.get_folder_path()) in ('None', '') :
        p = a.get_actor_location()
        if abs(p.x - 87236) < 50 and abs(p.y + 35414) < 50:
            print('SIL', l, p, a.point_light_component.get_editor_property('light_color'), a.point_light_component.get_editor_property('intensity')); sub.destroy_actor(a)
acts = sub.get_all_level_actors()
def mesh_of(a):
    if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh:
        return a.static_mesh_component.static_mesh.get_path_name()
    return ''
tubes = [a for a in acts if mesh_of(a).endswith(TUP_MESH)]
spl = [a for a in acts if a.get_actor_label() == 'Baglanti_R_P4'][0].get_components_by_class(unreal.SplineComponent)[0]
W = unreal.SplineCoordinateSpace.WORLD
def dist_at(p): return spl.get_distance_along_spline_at_spline_input_key(spl.find_input_key_closest_to_world_location(p))
d0 = dist_at([a for a in acts if a.get_actor_label()=='DAG_Tunel_Agzi_Guney'][0].get_actor_location())
d1 = dist_at([a for a in acts if a.get_actor_label()=='DAG_Tunel_Agzi_Kuzey'][0].get_actor_location())
def tube_for(p):
    best = None
    for t in tubes:
        lp = t.get_actor_transform().inverse_transform_location(p)
        if -5 <= lp.x <= 605 and abs(lp.y) < 300:
            if best is None or abs(lp.x - 300) < abs(best[1].x - 300): best = (t, lp)
    return best
d = d1 - 400.0; side = -1; n = 8
c = spl.get_location_at_distance_along_spline(d, W); r = spl.get_right_vector_at_distance_along_spline(d, W)
tb = tube_for(unreal.Vector(c.x, c.y, Z))
t, lp = tb; tr = t.get_actor_transform()
ry = tr.inverse_transform_direction(r).y
wy = (RI + 1) * side * (1 if ry > 0 else -1)
pos = tr.transform_location(unreal.Vector(lp.x, wy, Z))
tyaw = t.get_actor_rotation().yaw
yaw = tyaw - 90 if wy > 0 else tyaw + 90
lamp = sub.spawn_actor_from_object(LAMBA, pos, unreal.Rotator(roll=0, pitch=0, yaw=yaw))
lamp.set_actor_label('DAG_TunelLamba_%02d' % n); lamp.set_folder_path('Dag/03_TunelIsiklari')
smc = lamp.static_mesh_component; smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); smc.set_editor_property('cast_shadow', False)
fw = lamp.get_actor_forward_vector()
li = sub.spawn_actor_from_class(unreal.PointLight, unreal.Vector(pos.x + fw.x * 30, pos.y + fw.y * 30, Z), unreal.Rotator(0, 0, 0))
li.set_actor_label('DAG_TunelIsik_%02d' % n); li.set_folder_path('Dag/03_TunelIsiklari')
lc = li.point_light_component
lc.set_mobility(unreal.ComponentMobility.MOVABLE)
lc.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
lc.set_intensity(40.0); lc.set_attenuation_radius(1000.0)
lc.set_light_color(unreal.LinearColor(255 / 255.0, 190 / 255.0, 120 / 255.0, 1.0)); lc.set_cast_shadows(False)
print('YENI d_tunel=%.0f tup=%s pos=(%.0f,%.0f,%.0f) yaw=%.1f' % (d - d0, t.get_actor_label(), pos.x, pos.y, pos.z, yaw))
# dogrulama (t3b): tum lambalar
for lpa in sorted([a for a in sub.get_all_level_actors() if a.get_actor_label().startswith('DAG_TunelLamba_')], key=lambda a: a.get_actor_label()):
    p = lpa.get_actor_location(); fw = lpa.get_actor_forward_vector()
    hits = unreal.SystemLibrary.line_trace_multi(lpa, unreal.Vector(p.x + fw.x * 400, p.y + fw.y * 400, p.z), unreal.Vector(p.x - fw.x * 100, p.y - fw.y * 100, p.z),
                                                unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [lpa], unreal.DrawDebugTrace.NONE, True)
    out = []
    for h in hits:
        tt = h.to_tuple(); ip = tt[5]; ha = tt[9]
        out.append((ha.get_actor_label() if ha else None, round(math.hypot(ip.x - p.x, ip.y - p.y) * (1 if (ip.x - p.x) * fw.x + (ip.y - p.y) * fw.y >= 0 else -1), 1)))
    print('LAMBA', lpa.get_actor_label(), 'd_spline=%.0f d_tunel=%.0f' % (dist_at(p), dist_at(p) - d0), 'iz', out)
for a in sub.get_all_level_actors():
    if a.get_actor_label().startswith('DAG_TunelIsik_'):
        c2 = a.point_light_component; print('ISIK', a.get_actor_label(), round(dist_at(a.get_actor_location())), c2.get_editor_property('intensity'), c2.get_editor_property('light_color'), c2.get_editor_property('cast_shadows'), c2.mobility)
print('KALAN_BEYAZ', [a.get_actor_label() for a in sub.get_all_level_actors() if a.get_actor_label() == 'PointLight'])
