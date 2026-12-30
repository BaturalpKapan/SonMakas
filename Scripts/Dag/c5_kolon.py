import unreal, json
B = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/'
pts = json.load(open(B + 'delik_noktalar.json'))
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts = sub.get_all_level_actors()
LS = [a for a in acts if isinstance(a, (unreal.Landscape, unreal.LandscapeProxy))]
VIS = unreal.TraceTypeQuery.ECC_VISIBILITY
out = {}
for lab, L in pts.items():
    p = [a for a in acts if a.get_actor_label() == lab][0]
    T = p.get_actor_transform(); Z = p.get_actor_location().z
    res = []
    for x, y, h0, h1 in L:
        w = T.transform_location(unreal.Vector(x, y, 0))
        z = Z + 3000; hits = []
        for _ in range(8):
            h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(w.x, w.y, z), unreal.Vector(w.x, w.y, Z - 1000), VIS, True, LS, unreal.DrawDebugTrace.NONE, True)
            if not h: break
            t = h.to_tuple(); hz = t[5].z; a = t[9]
            hits.append([round(hz - Z, 1), a.get_actor_label() if a else '?'])
            z = hz - 2
        res.append([x, y, h0, h1, hits])
    out[lab] = res
json.dump(out, open(B + 'delik_kolon.json', 'w')); print('OK')
