"""READ-ONLY: XY geometry around the first switch Halka_M01 for a top-down plot."""
import unreal as u, json, pathlib
W = pathlib.Path(r'C:\Users\TR\Desktop\UnrealProjects\SonMakas\Scripts\MakasKontrol')
actors = u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
byl = {a.get_actor_label(): a for a in actors}
out = {'meshes': {}, 'splines': {}, 'points': {}}
for lab in ['SM_Halka_M01_01', 'SM_Halka_M01_02', 'SM_Halka_P2_01', 'SM_Halka_P2_02', 'SM_Halka_L51_03']:
    a = byl.get(lab)
    if not a: continue
    c = a.static_mesh_component; m = c.get_editor_property('static_mesh'); T = c.get_world_transform()
    pts = []
    try:
        for s in range(m.get_num_sections(0)):
            v = u.ProceduralMeshLibrary.get_section_from_static_mesh(m, 0, s)[0]
            pts += [[round(p.x), round(p.y), round(p.z)] for p in (T.transform_location(q) for q in list(v)[::3])]
    except Exception as e:
        out['err_' + lab] = str(e)
    out['meshes'][lab] = pts
for lab, comp in [('Halka_M01', 'YanHatYolu'), ('Baglanti_R_P2_B', 'RouteSpline'), ('Baglanti_R_P2_A', 'RouteSpline')]:
    a = byl[lab]; s = [x for x in a.get_components_by_class(u.SplineComponent)][0]
    L = s.get_spline_length(); n = 200
    out['splines'][lab] = [[round(p.x), round(p.y)] for p in (s.get_location_at_distance_along_spline(L * i / n, u.SplineCoordinateSpace.WORLD) for i in range(n + 1))]
for lab in ['Makas01_AyrimNoktasi', 'Makas01_YanHatGiris', 'BP_MakasKolu_Acik', 'SM_SonMakas_Raybus_Blueprint', 'PlayerStart', 'SM_IstasyonSinyali_Blueprint', 'SM_IstasyonSinyali_Blueprint2']:
    a = byl.get(lab)
    if a: p = a.get_actor_location(); out['points'][lab] = [round(p.x), round(p.y), round(p.z)]
b = [c for c in byl['Halka_M01'].get_components_by_class(u.BoxComponent)][0]
o, e, r = u.SystemLibrary.get_component_bounds(b); out['box'] = [o.x, o.y, e.x, e.y]
(W / 'geom_m01.json').write_text(json.dumps(out), encoding='utf-8'); print('MK_GEOM', {k: len(v) for k, v in out['meshes'].items()}, [k for k in out if k.startswith('err')])
