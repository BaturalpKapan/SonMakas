import unreal, math
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = sub.get_all_level_actors()
lands = [a for a in acts if isinstance(a, unreal.LandscapeProxy)]
print('LANDSCAPES', [(l.get_actor_label(), l.get_class().get_name()) for l in lands][:20], len(lands))
spl = [a for a in acts if a.get_actor_label() == 'Baglanti_R_P4'][0].get_components_by_class(unreal.SplineComponent)[0]
W = unreal.SplineCoordinateSpace.WORLD
def land_h(x, y):
    hits = unreal.SystemLibrary.line_trace_multi(lands[0], unreal.Vector(x, y, 30000), unreal.Vector(x, y, -10000),
                                                unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    res = []
    for h in hits:
        t = h.to_tuple(); res.append((t[9].get_actor_label() if t[9] else None, round(t[5].z)))
    return res
for d in (35639 - 300, 35639 - 1500, 35639 - 3000, 43305 + 300, 43305 + 1500, 43305 + 3000, 39500):
    c = spl.get_location_at_distance_along_spline(d, W); r = spl.get_right_vector_at_distance_along_spline(d, W)
    for lat in (-3000, -2000, -1500, -1000, -800, -550, 0, 550, 800, 1000, 1500, 2000, 3000):
        x, y = c.x + r.x * lat, c.y + r.y * lat
        print('P d=%d lat=%d (%d,%d)' % (d, lat, x, y), land_h(x, y))
