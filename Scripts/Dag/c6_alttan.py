import unreal, json
B = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/'
K = json.load(open(B + 'delik_kolon.json'))
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts = sub.get_all_level_actors()
LS = [a for a in acts if isinstance(a, (unreal.Landscape, unreal.LandscapeProxy))]
VIS = unreal.TraceTypeQuery.ECC_VISIBILITY
out = {}
for lab, res in K.items():
    p = [a for a in acts if a.get_actor_label() == lab][0]
    T = p.get_actor_transform(); Z = p.get_actor_location().z
    r2 = []
    for x, y, h0, h1, hits in res:
        w = T.transform_location(unreal.Vector(x, y, 0))
        h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(w.x, w.y, Z - 1000), unreal.Vector(w.x, w.y, Z + 3000), VIS, True, LS, unreal.DrawDebugTrace.NONE, True)
        if h:
            t = h.to_tuple(); r2.append([x, y, h0, h1, round(t[5].z - Z, 1), t[9].get_actor_label() if t[9] else '?'])
        else: r2.append([x, y, h0, h1, None, None])
    out[lab] = r2
json.dump(out, open(B + 'delik_alttan.json', 'w')); print('OK')
