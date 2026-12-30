# SonMakas - P4 tuneli: duvar lambalari + PointLight (idempotent). Tup parcalarinin gercek geometrisine gore yerlestirir.
import unreal, math
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LAMBA = unreal.load_asset('/Game/Cevre/Dag/Tunel/SM_Tunel_Lambasi/StaticMeshes/SM_Tunel_Lambasi')
TUP_MESH = 'SM_Tunel_Tup_6m.SM_Tunel_Tup_6m'
AGZI_MESH = 'SM_Tunel_Agzi.SM_Tunel_Agzi'
RI = 380.0; Z = 320.0; ARA = 1000.0; ICERI = 400.0

actors = sub.get_all_level_actors()
for a in actors:
    l = a.get_actor_label()
    if l.startswith('DAG_TunelLamba_') or l.startswith('DAG_TunelIsik_'):
        sub.destroy_actor(a)
actors = sub.get_all_level_actors()

def mesh_of(a):
    if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh:
        return a.static_mesh_component.static_mesh.get_path_name()
    return ''
tubes = [a for a in actors if mesh_of(a).endswith(TUP_MESH)]
portals = [a for a in actors if mesh_of(a).endswith(AGZI_MESH)]
spl = [a for a in actors if a.get_actor_label() == 'Baglanti_R_P4'][0].get_components_by_class(unreal.SplineComponent)[0]
W = unreal.SplineCoordinateSpace.WORLD

def dist_at(p):
    k = spl.find_input_key_closest_to_world_location(p)
    return spl.get_distance_along_spline_at_spline_input_key(k)
pd = sorted([(dist_at(p.get_actor_location()), p) for p in portals], key=lambda x: x[0])
d0, d1 = pd[0][0], pd[-1][0]
print('PORTAL_DIST', [(round(d), p.get_actor_label()) for d, p in pd], 'tunel boyu', round(d1 - d0))

# tup zinciri kontrolu
def tinfo(t):
    tr = t.get_actor_transform(); yaw = t.get_actor_rotation().yaw
    s = t.get_actor_location(); e = tr.transform_location(unreal.Vector(600, 0, 0))
    return s, e, yaw
tl = sorted(tubes, key=lambda t: dist_at(t.get_actor_location()))
for i, t in enumerate(tl):
    s, e, yaw = tinfo(t)
    sd = spl.get_location_at_distance_along_spline(dist_at(s), W)
    print('TUP', t.get_actor_label(), 'bas', round(s.x), round(s.y), 'son', round(e.x), round(e.y), 'yaw', round(yaw, 1),
          'raydan sapma', round(math.hypot(s.x - sd.x, s.y - sd.y)), 'cm')
    if i + 1 < len(tl):
        ns = tl[i + 1].get_actor_location()
        print('   -> sonraki bas ile fark', round(math.hypot(ns.x - e.x, ns.y - e.y)), 'cm')

def tube_for(p):
    best = None
    for t in tubes:
        lp = t.get_actor_transform().inverse_transform_location(p)
        if -5 <= lp.x <= 605 and abs(lp.y) < 300:
            if best is None or abs(lp.x - 300) < abs(best[1].x - 300): best = (t, lp)
    return best

n = 0; d = d0 + ICERI; side = 1
while d <= d1 - ICERI + 1:
    c = spl.get_location_at_distance_along_spline(d, W)
    r = spl.get_right_vector_at_distance_along_spline(d, W)
    sp_wall = unreal.Vector(c.x + r.x * side * (RI + 1), c.y + r.y * side * (RI + 1), Z)
    tb = tube_for(unreal.Vector(c.x, c.y, Z))
    if tb:
        t, lp = tb; tr = t.get_actor_transform()
        # tup ekseninde, ray tarafinin hangi duvar oldugu: sag vektoru tup yerel Y'sine cevir
        ry = tr.inverse_transform_direction(r).y
        wy = (RI + 1) * side * (1 if ry > 0 else -1)
        pos = tr.transform_location(unreal.Vector(lp.x, wy, Z))
        tyaw = t.get_actor_rotation().yaw
        yaw = tyaw - 90 if wy > 0 else tyaw + 90
        kaynak = t.get_actor_label(); sapma = math.hypot(pos.x - sp_wall.x, pos.y - sp_wall.y)
    else:
        pos = sp_wall
        yaw = math.degrees(math.atan2(-r.y * side, -r.x * side))
        kaynak = 'SPLINE(tup yok!)'; sapma = 0
    n += 1
    lamp = sub.spawn_actor_from_object(LAMBA, pos, unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    lamp.set_actor_label('DAG_TunelLamba_%02d' % n); lamp.set_folder_path('Dag/03_TunelIsiklari')
    smc = lamp.static_mesh_component; smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    smc.set_editor_property('cast_shadow', False)
    fw = lamp.get_actor_forward_vector()
    lpos = unreal.Vector(pos.x + fw.x * 30, pos.y + fw.y * 30, Z)
    li = sub.spawn_actor_from_class(unreal.PointLight, lpos, unreal.Rotator(0, 0, 0))
    li.set_actor_label('DAG_TunelIsik_%02d' % n); li.set_folder_path('Dag/03_TunelIsiklari')
    lc = li.point_light_component
    lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    lc.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
    lc.set_intensity(40.0)
    lc.set_attenuation_radius(1000.0)
    lc.set_light_color(unreal.LinearColor(255 / 255.0, 190 / 255.0, 120 / 255.0, 1.0))
    lc.set_cast_shadows(False)
    # dogrulama: lambanin arkasindan duvara dogru kisa iz (tup duvarina degiyor mu)
    hits = unreal.SystemLibrary.line_trace_multi(lamp, unreal.Vector(pos.x + fw.x * 20, pos.y + fw.y * 20, Z),
                                                unreal.Vector(pos.x - fw.x * 40, pos.y - fw.y * 40, Z),
                                                unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [lamp], unreal.DrawDebugTrace.NONE, True)
    wallhit = None
    for h in hits:
        ht = h.to_tuple(); ha = ht[9] if len(ht) > 9 else None
        if ha and ha != lamp:
            wallhit = (ha.get_actor_label(), round(ht[0 + 4].x - pos.x if False else math.hypot(ht[4].x - pos.x, ht[4].y - pos.y), 1)); break
    print('LAMBA %02d d=%.0f taraf=%s pos=(%.0f,%.0f,%.0f) yaw=%.1f kaynak=%s spline_farki=%.0fcm iz=%s' % (
        n, d - d0, 'sag' if side > 0 else 'sol', pos.x, pos.y, pos.z, yaw, kaynak, sapma, wallhit))
    d += ARA; side = -side
print('LAMBA_TOPLAM', n)
