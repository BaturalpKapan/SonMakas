import unreal, math, json
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = sub.get_all_level_actors()
lands = [a for a in acts if isinstance(a, unreal.LandscapeProxy)]
spl = [a for a in acts if a.get_actor_label() == 'Baglanti_R_P4'][0].get_components_by_class(unreal.SplineComponent)[0]
W = unreal.SplineCoordinateSpace.WORLD
def land(x, y):
    hits = unreal.SystemLibrary.line_trace_multi(lands[0], unreal.Vector(x, y, 30000), unreal.Vector(x, y, -10000),
                                                unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    for h in hits:
        t = h.to_tuple()
        if t[9] and isinstance(t[9], unreal.LandscapeProxy): return round(t[5].z)
    return None
D0, D1 = 35639, 43305
rows = []
d = D0
while d <= D1 + 1:
    c = spl.get_location_at_distance_along_spline(d, W); r = spl.get_right_vector_at_distance_along_spline(d, W)
    row = {'m': round((d - D0) / 100), 'x': round(c.x), 'y': round(c.y)}
    for lat in (-1500, -800, -550, 0, 550, 800, 1500):
        row[str(lat)] = land(c.x + r.x * lat, c.y + r.y * lat)
    rows.append(row); d += 500
print('m | x | y | sol15 | sol8 | sol5.5 | eksen | sag5.5 | sag8 | sag15   (cm, tup tepesi 852)')
for r_ in rows:
    print('TAB', r_['m'], r_['x'], r_['y'], r_['-1500'], r_['-800'], r_['-550'], r_['0'], r_['550'], r_['800'], r_['1500'])
json.dump(rows, open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/tunel_ustu_yukseklik.json', 'w'), indent=1)
