import unreal, json
acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
X0, X1, Y0, Y1 = 69970 - 2500, 81970 + 2500, -52000 - 2500, -28000 + 2500
out = []
for a in acts:
    if isinstance(a, unreal.LandscapeProxy): continue
    try: o, e = a.get_actor_bounds(False)
    except Exception: continue
    if e.x > 200000 or e.y > 200000: continue
    if o.x + e.x < X0 or o.x - e.x > X1 or o.y + e.y < Y0 or o.y - e.y > Y1: continue
    sp = a.get_components_by_class(unreal.SplineComponent)
    pts = []
    for s in sp:
        L = s.get_spline_length(); n = max(2, int(L / 200))
        pts += [[round(v.x), round(v.y), round(v.z)] for v in (s.get_location_at_distance_along_spline(L * i / n, unreal.SplineCoordinateSpace.WORLD) for i in range(n + 1))]
    out.append(dict(label=a.get_actor_label(), cls=a.get_class().get_name(), min=[round((o - e).x), round((o - e).y), round((o - e).z)], max=[round((o + e).x), round((o + e).y), round((o + e).z)], spline=pts))
json.dump(out, open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/dikis_tmp/band_aktorler.json', 'w'))
for d in out: print(d['label'], d['cls'], d['min'], d['max'], 'splinepts', len(d['spline']))
