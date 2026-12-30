# SonMakas - R_P4 yarmalarina tas istinat duvarlari (idempotent). Landscape'e dokunmaz.
import unreal, math, json
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
DUVAR = unreal.load_asset('/Game/Cevre/Dag/Tunel/SM_IstinatDuvari_Tas_6m/StaticMeshes/SM_IstinatDuvari_Tas_6m')
AGZI_MESH = 'SM_Tunel_Agzi.SM_Tunel_Agzi'
ESIK = 150.0; LAT = 500.0; MOD = 600.0; ADIM = 100.0
for a in sub.get_all_level_actors():
    if a.get_actor_label().startswith('DAG_Istinat_'): sub.destroy_actor(a)
acts = sub.get_all_level_actors()
lands = [a for a in acts if isinstance(a, unreal.LandscapeProxy)]
spl = [a for a in acts if a.get_actor_label() == 'Baglanti_R_P4'][0].get_components_by_class(unreal.SplineComponent)[0]
W = unreal.SplineCoordinateSpace.WORLD
def mesh_of(a):
    if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh:
        return a.static_mesh_component.static_mesh.get_path_name()
    return ''
portals = [a for a in acts if mesh_of(a).endswith(AGZI_MESH)]
def dist_at(p):
    return spl.get_distance_along_spline_at_spline_input_key(spl.find_input_key_closest_to_world_location(p))
pdist = sorted(dist_at(p.get_actor_location()) for p in portals)
T0, T1 = pdist[0] - 120, pdist[-1] + 120     # agiz govdesi disari 1.2 m (agizlar ters yerlestirilmis: govde disarida)
ign = [a for a in acts if not isinstance(a, unreal.LandscapeProxy)]

def land_h(x, y):
    hits = unreal.SystemLibrary.line_trace_multi(lands[0], unreal.Vector(x, y, 30000), unreal.Vector(x, y, -10000),
                                                unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    for h in hits:
        t = h.to_tuple()
        if t[9] and isinstance(t[9], unreal.LandscapeProxy): return t[5].z
    return None

def pt(d, lat):
    c = spl.get_location_at_distance_along_spline(d, W); r = spl.get_right_vector_at_distance_along_spline(d, W)
    return c.x + r.x * lat, c.y + r.y * lat

# bolge: Y -50000..-28000, X>76000
L = spl.get_spline_length()
ds = [i * ADIM for i in range(int(L / ADIM) + 1)]
def in_area(d):
    c = spl.get_location_at_distance_along_spline(d, W)
    return -50000 <= c.y <= -28000 and c.x > 76000
samples = {}   # (d, side) -> (h55, h80, h45)
for d in ds:
    if not in_area(d) or T0 <= d <= T1: continue
    for side in (-1, 1):
        hs = [land_h(*pt(d, side * l)) for l in (550, 800, 450)]
        samples[(d, side)] = hs
def high(d, side):
    hs = samples.get((d, side));
    return hs is not None and any(h is not None and h > ESIK for h in hs[:2])
rapor = {'T0': T0, 'T1': T1, 'kosular': [], 'duvarlar': []}
# profil cikti (agiz disinda 60 m)
for nm, rng in (('GUNEY', [T0 - i * ADIM for i in range(0, 61)]), ('KUZEY', [T1 + i * ADIM for i in range(0, 61)])):
    for d in rng[::5]:
        dd = round(d / ADIM) * ADIM
        print('PROFIL', nm, 'mesafe_m=%d' % round(abs(d - (T0 if nm == 'GUNEY' else T1)) / 100), 'sol(5.5,8,4.5)=', [None if h is None else round(h) for h in samples.get((dd, -1), [])],
              'sag=', [None if h is None else round(h) for h in samples.get((dd, 1), [])])
n = 0
for side in (-1, 1):
    # kosulari bul
    keys = sorted(d for (d, s) in samples if s == side)
    runs = []; cur = None
    for d in keys:
        if high(d, side):
            if cur and d - cur[1] <= ADIM + 1: cur[1] = d
            else:
                cur = [d, d]; runs.append(cur)
    for a, b in runs:
        # agza bitisik kosular agiz yuzune yapissin
        if abs(a - (T1 + ADIM)) <= ADIM * 2 or abs(a - T1) <= ADIM * 2: a = T1
        if abs(b - (T0 - ADIM)) <= ADIM * 2 or abs(b - T0) <= ADIM * 2: b = T0
        length = b - a
        if length < 200: continue
        k = max(1, int(math.ceil(length / MOD)))
        # agiza bitisikse agizdan disari dogru diz
        start = a if a == T1 or b != T0 else b - k * MOD
        rapor['kosular'].append((side, round(a), round(b), k))
        for i in range(k):
            mid = start + i * MOD + MOD / 2
            c = spl.get_location_at_distance_along_spline(mid, W); r = spl.get_right_vector_at_distance_along_spline(mid, W)
            tg = spl.get_tangent_at_distance_along_spline(mid, W)
            tyaw = math.degrees(math.atan2(tg.y, tg.x))
            yaw = tyaw + 180 if side > 0 else tyaw
            pos = unreal.Vector(c.x + r.x * side * LAT, c.y + r.y * side * LAT, 0)
            n += 1
            w = sub.spawn_actor_from_object(DUVAR, pos, unreal.Rotator(roll=0, pitch=0, yaw=yaw))
            w.set_actor_label('DAG_Istinat_%02d' % n); w.set_folder_path('Dag/04_Istinat')
            # yuz onunde (4.5 m) ve arkasinda (5.5/8 m) zemin
            h45 = land_h(*pt(mid, side * 450)); h55 = land_h(*pt(mid, side * 550)); h8 = land_h(*pt(mid, side * 800))
            hb = land_h(*pt(mid, side * 630))
            info = dict(ad='DAG_Istinat_%02d' % n, taraf='sag' if side > 0 else 'sol', d=round(mid), x=round(pos.x), y=round(pos.y), yaw=round(yaw, 1),
                        zemin_on_4_5m=None if h45 is None else round(h45), zemin_arka_5_5m=None if h55 is None else round(h55),
                        zemin_6_3m=None if hb is None else round(hb), zemin_8m=None if h8 is None else round(h8))
            rapor['duvarlar'].append(info); print('DUVAR', info)
print('KOSULAR', rapor['kosular'])
print('DUVAR_TOPLAM', n)
json.dump(rapor, open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/istinat_rapor.json', 'w'), indent=1)
