import unreal, json
exec(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/f_ortak.py').read())
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/'
A, B = LS['Landscape3'], LS['Ag_Zemin_2_-1']
rows = []
for y in range(-56000, -23999, 100):
    a1 = h(75960, y, A); a2 = h(75969.5, y, A); b1 = h(75970.5, y, B); b2 = h(75980, y, B)
    d = None if (a2 is None or b1 is None) else round(b1 - a2, 2)
    rows.append([y, a1, a2, b1, b2, d])
json.dump({'cols': ['y', 'A_75960', 'A_75969.5', 'B_75970.5', 'B_75980', 'B_minus_A_at_edge'], 'rows': rows}, open(D + 'dikis_olcum_sonra.json', 'w'))
print('SEAM rows', len(rows))
# holes: landscape-only traces on the same grid as delik_harita.json
old = json.load(open(D + 'delik_harita.json'))
allacts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
LSall = [a for a in allacts if isinstance(a, unreal.LandscapeProxy)]
others = [a for a in allacts if not isinstance(a, unreal.LandscapeProxy)]
res = {}
for lab, v in old.items():
    Z = v['loc'][2]; nold = nnew = changed = dz = 0
    for c in v['cells']:
        wx, wy = c[5], c[6]
        hh = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(wx, wy, Z + 3000), unreal.Vector(wx, wy, Z - 3000), VIS, True, others, unreal.DrawDebugTrace.NONE, True)
        sz = round(hh.to_tuple()[5].z - Z, 1) if hh else None
        nold += c[3] is None; nnew += sz is None
        if (c[3] is None) != (sz is None): changed += 1
        elif sz is not None: dz = max(dz, abs(sz - c[3]))
    res[lab] = dict(miss_before=nold, miss_after=nnew, flipped=changed, max_dz=dz)
print('HOLES', res)
tun = [(a.get_actor_label(), a.get_actor_bounds(False)) for a in allacts if a.get_actor_label().startswith('DAG_Tunel_')]
mind = min(((o.x - e.x) - 75970 if o.x - e.x > 75970 else 75970 - (o.x + e.x), l) for l, (o, e) in tun)
print('TUNNEL', len(tun), 'nearest x-gap to seam (cm, bounds)', mind)
print('TUN_X', sorted(set((round((o - e).x), round((o + e).x)) for l, (o, e) in tun))[:12])
print('DONE')
