import unreal, json, math
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts = sub.get_all_level_actors()
LS = [a for a in acts if isinstance(a, (unreal.Landscape, unreal.LandscapeProxy))]
print('LS', [a.get_actor_label() for a in LS])
VIS = unreal.TraceTypeQuery.ECC_VISIBILITY
out = {}
for lab in ['DAG_Tunel_Agzi_Guney', 'DAG_Tunel_Agzi_Kuzey']:
    p = [a for a in acts if a.get_actor_label() == lab][0]
    T = p.get_actor_transform(); L = p.get_actor_location(); R = p.get_actor_rotation()
    print(lab, L, R, p.get_actor_scale3d())
    near = []
    for a in acts:
        if a in LS: continue
        try:
            o, e = a.get_actor_bounds(False)
        except Exception: continue
        if abs(o.x - L.x) < 5000 + e.x and abs(o.y - L.y) < 5000 + e.y: near.append(a)
    print(' near', len(near))
    cells = []
    for fx in range(-25, 12):          # local x in m (negative = in front / outside)
        for ly in range(-15, 16):
            w = T.transform_location(unreal.Vector(fx * 100.0, ly * 100.0, 0))
            s = unreal.Vector(w.x, w.y, L.z + 3000); e = unreal.Vector(w.x, w.y, L.z - 3000)
            h = unreal.SystemLibrary.line_trace_single(world, s, e, VIS, True, near, unreal.DrawDebugTrace.NONE, True)
            lz = round(h.to_tuple()[5].z - L.z, 1) if h else None
            h2 = unreal.SystemLibrary.line_trace_single(world, s, e, VIS, True, LS, unreal.DrawDebugTrace.NONE, True)
            if h2:
                t = h2.to_tuple(); a = t[9]
                sz = round(t[5].z - L.z, 1); sa = a.get_actor_label() if a else '?'
            else: sz, sa = None, None
            cells.append([fx, ly, lz, sz, sa, round(w.x, 1), round(w.y, 1)])
    out[lab] = {'loc': [L.x, L.y, L.z], 'yaw': R.yaw, 'cells': cells}
json.dump(out, open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/delik_harita.json', 'w'))
print('DONE')
