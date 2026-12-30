import unreal
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts = sub.get_all_level_actors()
z = [a for a in acts if a.get_actor_label().startswith('Ag_Zemin')]
print('AG_ZEMIN', [(a.get_actor_label(), a.get_class().get_name()) for a in z][:5])
spl = [a for a in acts if a.get_actor_label() == 'Baglanti_R_P4'][0].get_components_by_class(unreal.SplineComponent)[0]
W = unreal.SplineCoordinateSpace.WORLD
VIS = unreal.TraceTypeQuery.ECC_VISIBILITY
def multi(x, y):
    hs = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x, y, 1500), unreal.Vector(x, y, -500), VIS, True, [], unreal.DrawDebugTrace.NONE, True)
    out = []
    ign = []
    # line_trace_multi stops at first blocking hit; iterate by ignoring hit actors
    for _ in range(6):
        h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 1500), unreal.Vector(x, y, -500), VIS, True, ign, unreal.DrawDebugTrace.NONE, True)
        if not h: break
        t = h.to_tuple(); a = t[9]
        out.append((round(t[5].z, 1), a.get_actor_label() if a else None))
        if not a: break
        ign.append(a)
    return out
for name, d0, sgn in [('GUNEY', 35639, -1), ('KUZEY', 43305, 1)]:
    print('=====', name, '(rel>0 = disari/portal onu)')
    for rel in range(-300, 1001, 50):
        d = d0 + sgn * rel
        p = spl.get_location_at_distance_along_spline(d, W); r = spl.get_right_vector_at_distance_along_spline(d, W)
        row = []
        for o in (-200, -75, 0, 75, 200):
            hs = multi(p.x + r.x * o, p.y + r.y * o)
            row.append('%d:%s' % (o, ' | '.join('%s@%s' % (l.replace('DAG_Tunel_', '').replace('Ag_Zemin', 'LS'), zz) for zz, l in hs if not (l or '').startswith(('Baglanti', 'Ray')))))
        print('rel %5d  ' % rel + '   '.join(row))
