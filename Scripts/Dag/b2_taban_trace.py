import unreal, math
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts = sub.get_all_level_actors()
for n in ['SM_Tunel_Tup_6m', 'SM_Tunel_Agzi']:
    for p in ['Balast']:
        mi = unreal.load_asset('/Game/Cevre/Dag/Tunel/%s/Materials/%s' % (n, p))
        print('MAT', n, type(mi).__name__, mi.get_path_name(), getattr(mi, 'parent', None) and mi.parent.get_path_name())
    m = unreal.load_asset('/Game/Cevre/Dag/Tunel/%s/StaticMeshes/%s' % (n, n))
    bs = m.get_editor_property('body_setup')
    print('COLL', n, bs.get_editor_property('collision_trace_flag') if bs else None)
spl = [a for a in acts if a.get_actor_label() == 'Baglanti_R_P4'][0].get_components_by_class(unreal.SplineComponent)[0]
W = unreal.SplineCoordinateSpace.WORLD
g = [a for a in acts if a.get_actor_label() == 'DAG_Tunel_Agzi_Guney'][0].get_actor_location()
k = [a for a in acts if a.get_actor_label() == 'DAG_Tunel_Agzi_Kuzey'][0].get_actor_location()
dg = spl.get_distance_along_spline_at_spline_input_key(spl.find_input_key_closest_to_world_location(g))
dk = spl.get_distance_along_spline_at_spline_input_key(spl.find_input_key_closest_to_world_location(k))
lo, hi = min(dg, dk), max(dg, dk)
print('PORTAL_DIST guney %.0f kuzey %.0f' % (dg, dk))
# span: 2 m in front of each portal face. portal mesh extends X -695..120 local; face side unknown -> trace generous range and classify
def trace(x, y):
    h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 300), unreal.Vector(x, y, -500), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    if not h: return None, None
    t = h.to_tuple()
    return t[4].z if False else t[5].z, (t[9].get_actor_label() if t[9] else None)
res = []
d = lo - 1200
bad = []
while d <= hi + 1200:
    p = spl.get_location_at_distance_along_spline(d, W)
    r = spl.get_right_vector_at_distance_along_spline(d, W)
    row = []
    for o in (0, -75, 75):
        z, a = trace(p.x + r.x * o, p.y + r.y * o)
        row.append((o, None if z is None else round(z, 1), a))
    print('D %6.0f rel_g %6.0f rel_k %6.0f' % (d, d - dg, d - dk), row)
    res.append((d, row))
    d += 200
