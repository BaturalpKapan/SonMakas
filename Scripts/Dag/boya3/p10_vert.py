import sys; sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3')
import importlib, bo3; importlib.reload(bo3)
import unreal, json
out = {}; extra = {}
SKIP_CLS = ('Landscape', 'WaterBrushManager', 'SkyAtmosphere', 'SkyLight', 'ExponentialHeightFog', 'LocalFogVolume', 'PlayerStart', 'TargetPoint', 'PointLight', 'CineCameraActor', 'CameraRig_Rail', 'WaterZone', 'InstancedFoliageActor')
for a in bo3.acts:
    cls = type(a).__name__; lab = a.get_actor_label()
    if cls in SKIP_CLS or lab == 'SM_SkySphere': continue
    pts = set()
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if isinstance(c, unreal.InstancedStaticMeshComponent): continue
        sm = c.get_editor_property('static_mesh')
        if sm is None: continue
        T = c.get_world_transform()
        try:
            for s in range(sm.get_num_sections(0)):
                v, tri, nrm, uv, tan = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(sm, 0, s)
                for p in v:
                    w = T.transform_location(p)
                    pts.add((round(w.x / 25) * 25, round(w.y / 25) * 25, round(w.z)))
        except Exception as ex: print('ERR', lab, ex)
    if pts: out[cls + '|' + str(a.get_folder_path()) + '|' + lab] = sorted(pts)
    for c in a.get_components_by_class(unreal.SplineComponent):
        Ln = c.get_spline_length(); n = int(Ln // 50) + 1
        out['SPLINE|' + cls + '|' + lab + '|' + c.get_name()] = [(lambda p: (p.x, p.y, p.z))(c.get_location_at_distance_along_spline(min(Ln, k*50), unreal.SplineCoordinateSpace.WORLD)) for k in range(n)]
    if cls == 'WaterBodyLake':
        l = a.get_actor_location(); o, e = a.get_actor_bounds(False)
        extra['lake'] = dict(loc=[l.x, l.y, l.z], o=[o.x, o.y, o.z], e=[e.x, e.y, e.z])
# foliage instances
for a in bo3.acts:
    if type(a).__name__ != 'InstancedFoliageActor': continue
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        sm = c.get_editor_property('static_mesh'); nm = sm.get_name() if sm else '?'
        locs = []
        for i in range(c.get_instance_count()):
            t = c.get_instance_transform(i, True); locs.append((t.translation.x, t.translation.y, t.translation.z))
        extra.setdefault('foliage', {}).setdefault(nm, []).extend(locs)
json.dump(out, open(bo3.B3 + '/vert_hepsi.json', 'w'))
json.dump(extra, open(bo3.B3 + '/extra.json', 'w'))
print(len(out), {k: len(v) for k, v in extra.get('foliage', {}).items()}, extra.get('lake'))
