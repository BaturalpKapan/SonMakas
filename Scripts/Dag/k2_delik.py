import unreal, json
exec(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/f_ortak.py').read())
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/'
old = json.load(open(D + 'delik_harita.json'))
allacts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
res = {}
for lab, v in old.items():
    p = [a for a in allacts if a.get_actor_label() == lab][0]
    L = p.get_actor_location(); Z = L.z
    near = []
    for a in allacts:
        if isinstance(a, unreal.LandscapeProxy): continue
        try: o, e = a.get_actor_bounds(False)
        except Exception: continue
        if abs(o.x - L.x) < 5000 + e.x and abs(o.y - L.y) < 5000 + e.y: near.append(a)
    nold = nnew = flip = 0; dz = 0
    for c in v['cells']:
        wx, wy = c[5], c[6]
        hh = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(wx, wy, Z + 3000), unreal.Vector(wx, wy, Z - 3000), VIS, True, near, unreal.DrawDebugTrace.NONE, True)
        lz = round(hh.to_tuple()[5].z - Z, 1) if hh else None
        nold += c[2] is None; nnew += lz is None
        if (c[2] is None) != (lz is None): flip += 1
        elif lz is not None: dz = max(dz, abs(lz - c[2]))
    res[lab] = dict(hole_cells_before=nold, hole_cells_after=nnew, flipped=flip, max_dz=dz)
print('HOLES', res)
