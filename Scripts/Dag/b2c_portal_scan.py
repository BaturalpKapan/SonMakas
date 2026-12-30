import unreal
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts = sub.get_all_level_actors()
LS = [a for a in acts if isinstance(a, (unreal.Landscape, unreal.LandscapeProxy))]
spl = [a for a in acts if a.get_actor_label() == 'Baglanti_R_P4'][0].get_components_by_class(unreal.SplineComponent)[0]
W = unreal.SplineCoordinateSpace.WORLD
VIS = unreal.TraceTypeQuery.ECC_VISIBILITY
def tr(x, y, z0, ign):
    h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, z0), unreal.Vector(x, y, -500), VIS, True, ign, unreal.DrawDebugTrace.NONE, True)
    if not h: return None
    t = h.to_tuple(); a = t[9]
    return (round(t[5].z, 1), (a.get_actor_label() if a else '?').replace('DAG_Tunel_', '').replace('Ag_Zemin', 'LS'))
def fmt(h): return 'BOS' if h is None else '%s@%s' % (h[1], h[0])
for name, d0, sgn in [('GUNEY', 35639, -1), ('KUZEY', 43305, 1)]:
    print('=====', name, 'rel>0 = portal onu (disari). ilk=ilk vurus z0=500, yapi=landscape yok sayilarak')
    for rel in range(-400, 451, 25):
        d = d0 + sgn * rel
        p = spl.get_location_at_distance_along_spline(d, W); r = spl.get_right_vector_at_distance_along_spline(d, W)
        row = []
        for o in (-250, -75, 0, 75, 250):
            x, y = p.x + r.x * o, p.y + r.y * o
            a = tr(x, y, 500, []); b = tr(x, y, 500, LS)
            row.append('%d: %s / %s' % (o, fmt(a), fmt(b)))
        print('rel %4d  ' % rel + '  ;  '.join(row))
