import unreal
f = open("C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/cim_sade/h4_out.txt","w")
def P(*a): f.write(" ".join(str(x) for x in a)+"\n"); f.flush()
sm = unreal.load_asset("/Game/Cevre/Cim/Sade/SM_CimSade_A")
P("DIR", [n for n in dir(sm) if any(k in n.lower() for k in ("source","build","lod","normal","coll","body","tri","vert","nanite","mesh_desc","sub"))])
for n in ("get_editor_subsystem",):
    P("sub", unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem), unreal.get_editor_subsystem(unreal.EditorAssetSubsystem))
try:
    sm0 = sm.get_source_model(0) if hasattr(sm,"get_source_model") else None
    P("SRCMODEL", sm0)
    if sm0: P("BUILD", sm0.get_editor_property("build_settings"))
except Exception as e: P("srcmodel err", e)
bs = sm.get_editor_property("body_setup")
P("BODY", bs, bs.get_editor_property("collision_trace_flag") if bs else None)
if bs:
    ag = bs.get_editor_property("agg_geom"); P("AGG", [len(ag.get_editor_property(k)) for k in ("box_elems","sphere_elems","sphyl_elems","convex_elems")])
P("NUMTRI", sm.get_num_triangles(0) if hasattr(sm,"get_num_triangles") else "-", "NUMLODS", sm.get_num_lods(), "NUMVERT", sm.get_num_vertices(0) if hasattr(sm,"get_num_vertices") else "-")
md = sm.get_static_mesh_description(0)
P("MD DIR", [n for n in dir(md) if "normal" in n.lower() or "attribute" in n.lower() or "vertex_instance" in n.lower()][:60])
