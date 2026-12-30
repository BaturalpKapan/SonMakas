# cim_sade (open editor): keep imported normals (recompute off), no collision, Nanite off; verify normals point up; save.
import unreal
f = open("C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/cim_sade/r1_out.txt","w")
def P(*a):
    s=" ".join(str(x) for x in a); f.write(s+"\n"); f.flush(); print(s)
EAL = unreal.EditorAssetLibrary
SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
NAMES = ["SM_CimSade_A","SM_CimSade_B","SM_CimSade_C","SM_CimSade_Kuru","SM_CimSade_CicekS","SM_CimSade_CicekB"]
for n in NAMES:
    p = "/Game/Cevre/Cim/Sade/" + n
    sm = unreal.load_asset(p)
    bs = SMS.get_lod_build_settings(sm, 0)
    before = (bs.get_editor_property("recompute_normals"), bs.get_editor_property("recompute_tangents"))
    if before[0]:
        bs.set_editor_property("recompute_normals", False)
        SMS.set_lod_build_settings(sm, 0, bs)
    SMS.remove_collisions(sm)
    body = sm.get_editor_property("body_setup")
    if body: body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
    ns = sm.get_editor_property("nanite_settings")
    if ns.get_editor_property("enabled"):
        ns.set_editor_property("enabled", False); sm.set_editor_property("nanite_settings", ns)
    bs2 = SMS.get_lod_build_settings(sm, 0)
    ag = body.get_editor_property("agg_geom") if body else None
    P(n, "recompute_normals before/after", before[0], bs2.get_editor_property("recompute_normals"), "tangents", bs2.get_editor_property("recompute_tangents"),
      "nanite", sm.get_editor_property("nanite_settings").get_editor_property("enabled"),
      "simplecol", SMS.get_simple_collision_count(sm), "convex", len(ag.get_editor_property("convex_elems")) if ag else "-",
      "trace", body.get_editor_property("collision_trace_flag") if body else None,
      "tris", sm.get_num_triangles(0), "verts", sm.get_num_vertices(0), "lods", sm.get_num_lods())
    P("  SAVE", EAL.save_asset(p, only_if_is_dirty=False))
P("R1 BITTI")
# normal check via OBJ export (render data LOD0)
import os
for n in NAMES:
    t = unreal.AssetExportTask(); t.object = unreal.load_asset("/Game/Cevre/Cim/Sade/" + n)
    t.filename = "C:/Users/TR/Desktop/UnrealProjects/SonMakas/Saved/DagYedek/cimsade_normal_kontrol/" + n + ".obj"
    t.automated = True; t.prompt = False; t.replace_identical = True
    os.makedirs(os.path.dirname(t.filename), exist_ok=True)
    ok = unreal.Exporter.run_asset_export_task(t)
    zs = []; ups = 0
    if ok and os.path.exists(t.filename):
        for line in open(t.filename):
            if line.startswith("vn "):
                x, y, z = map(float, line.split()[1:4]); zs.append((x, y, z))
    P("NORMALS", n, "export", ok, "count", len(zs), "sample", zs[:3])
P("R1 NORMAL BITTI")
