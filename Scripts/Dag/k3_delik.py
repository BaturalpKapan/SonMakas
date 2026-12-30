import unreal, json
exec(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/f_ortak.py').read())
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/'
old = json.load(open(D + 'delik_harita.json'))
allacts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
LSall = [a for a in allacts if isinstance(a, unreal.LandscapeProxy)]
IGN = [a for a in allacts if not isinstance(a, unreal.LandscapeProxy)]
out = {}
for lab, v in old.items():
    p = [a for a in allacts if a.get_actor_label() == lab][0]
    Z = p.get_actor_location().z
    cells = []
    for c in v['cells']:
        wx, wy = c[5], c[6]
        rs = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(wx, wy, Z + 50000), unreal.Vector(wx, wy, Z - 50000), VIS, True, IGN, unreal.DrawDebugTrace.NONE, True)
        hits = [(t[9].get_actor_label(), round(t[5].z - Z, 1)) for t in (x.to_tuple() for x in (rs or [])) if t[9] in LSall]
        cells.append([wx, wy, hits])
    out[lab] = cells
json.dump(out, open(D + 'dikis_tmp/portal_ls_hits.json', 'w'))
print('DONE')
