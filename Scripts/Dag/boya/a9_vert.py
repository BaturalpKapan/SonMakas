import sys, json
sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya')
import importlib, bo; importlib.reload(bo)
import unreal
env = json.load(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya/envanter.json'))
want = set(x['label'] for x in env if x['cls'] in ('StaticMeshActor', 'Actor', 'StationSignal') and x['label'] != 'SM_SkySphere' and not x['folder'].startswith('Dag/03'))
out = {}
for a in bo.acts:
    lab = a.get_actor_label()
    if lab not in want: continue
    pts = set()
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        sm = c.get_editor_property('static_mesh')
        if sm is None: continue
        T = c.get_world_transform()
        for s in range(sm.get_num_sections(0)):
            v, tri, nrm, uv, tan = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(sm, 0, s)
            for p in v:
                w = T.transform_location(p)
                pts.add((round(w.x / 25) * 25, round(w.y / 25) * 25, round(w.z)))
    out[lab] = sorted(pts)
    print(lab, len(pts))
# splines
for a in bo.acts:
    for c in a.get_components_by_class(unreal.SplineComponent):
        Ln = c.get_spline_length(); n = int(Ln // 50) + 1
        out['SPLINE:' + a.get_actor_label()] = [(lambda p: (p.x, p.y, p.z))(c.get_location_at_distance_along_spline(min(Ln, k*50), unreal.SplineCoordinateSpace.WORLD)) for k in range(n)]
        print('spline', a.get_actor_label(), round(Ln))
json.dump(out, open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya/vert.json', 'w'))
