# cim_sade: import 6 GLBs (Interchange, automated), share one set of 10 materials, Nanite off, no collision,
# keep imported normals; verify and save. Headless: UnrealEditor-Cmd SonMakas.uproject -run=pythonscript -script=<this>
import unreal
OUT = "C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/cim_sade/h3_out.txt"
f = open(OUT, "w")
def P(*a):
    s = " ".join(str(x) for x in a); f.write(s + "\n"); f.flush(); print(s)
SRC = "C:/Users/TR/Desktop/UnrealProjects/SonMakas/Assetler/CimSade/"
ROOT = "/Game/Cevre/Cim/Sade"; TMP = ROOT + "/_imp"; MATD = ROOT + "/Materials"
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
SMS = unreal.EditorStaticMeshLibrary
NAMES = ["SM_CimSade_A","SM_CimSade_B","SM_CimSade_C","SM_CimSade_Kuru","SM_CimSade_CicekS","SM_CimSade_CicekB"]
MATS = {'Cim_Dip':(0.045,0.095,0.025),'Cim_Orta':(0.095,0.200,0.045),'Cim_Uc1':(0.170,0.320,0.060),'Cim_Uc2':(0.140,0.290,0.055),
 'Cim_Uc3':(0.220,0.360,0.075),'Kuru_Dip':(0.110,0.090,0.040),'Kuru_Uc':(0.330,0.265,0.110),'Cicek_Sari':(0.620,0.420,0.040),
 'Cicek_Beyaz':(0.760,0.730,0.640),'Cicek_Gobek':(0.520,0.300,0.030)}

for n in NAMES:
    if EAL.does_asset_exist(ROOT + "/" + n): P("ZATEN VAR, DURDU", n); raise SystemExit
tasks = []
for n in NAMES:
    t = unreal.AssetImportTask(); t.filename = SRC + n + ".glb"; t.destination_path = TMP
    t.automated = True; t.save = False; t.replace_existing = True; tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)

# shared materials: first instance of each name
shared = {}
for t in tasks:
    for p in t.imported_object_paths:
        nm = p.split(".")[-1]
        if "/Materials/" in p and nm not in shared:
            dst = MATD + "/" + nm
            P("MAT DUP", p, "->", dst, bool(EAL.duplicate_asset(p.split(".")[0], dst)))
            shared[nm] = unreal.load_asset(dst)
P("SHARED", sorted(shared))

def descmat(m):
    base = m.get_base_material()
    r = [m.get_class().get_name(), "parent=" + (m.get_editor_property("parent").get_path_name() if isinstance(m, unreal.MaterialInstance) else "-"),
         "base=" + base.get_path_name(), "blend=" + str(base.get_editor_property("blend_mode")),
         "twosided_base=" + str(base.get_editor_property("two_sided"))]
    if isinstance(m, unreal.MaterialInstanceConstant):
        bpo = m.get_editor_property("base_property_overrides")
        r.append("ovr_twosided=%s/%s ovr_blend=%s/%s" % (bpo.get_editor_property("override_two_sided"), bpo.get_editor_property("two_sided"),
                 bpo.get_editor_property("override_blend_mode"), bpo.get_editor_property("blend_mode")))
        for pn in MEL.get_vector_parameter_names(m):
            r.append("V %s=%s" % (pn, MEL.get_material_instance_vector_parameter_value(m, pn)))
        for pn in MEL.get_scalar_parameter_names(m):
            r.append("S %s=%s" % (pn, MEL.get_material_instance_scalar_parameter_value(m, pn)))
    return " | ".join(r)
for nm, m in sorted(shared.items()): P("MAT", nm, "expected", MATS.get(nm), "::", descmat(m))

for n in NAMES:
    src = TMP + "/" + n + "/StaticMeshes/" + n
    dst = ROOT + "/" + n
    P("MOVE", src, "->", dst, EAL.rename_asset(src, dst))
    sm = unreal.load_asset(dst)
    # materials -> shared
    mats = list(sm.get_editor_property("static_materials"))
    for i, sl in enumerate(mats):
        slot = str(sl.get_editor_property("material_slot_name"))
        cur = sl.get_editor_property("material_interface")
        key = slot if slot in shared else (cur.get_name() if cur else None)
        if key in shared: sl.set_editor_property("material_interface", shared[key])
        else: P("  !! slot eslesmedi", slot, cur)
    sm.set_editor_property("static_materials", mats)
    # nanite off
    ns = sm.get_editor_property("nanite_settings"); ns.set_editor_property("enabled", False); sm.set_editor_property("nanite_settings", ns)
    # keep normals
    bs = SMS.get_lod_build_settings(sm, 0)
    P("  build before recompute_normals=%s recompute_tangents=%s" % (bs.get_editor_property("recompute_normals"), bs.get_editor_property("recompute_tangents")))
    bs.set_editor_property("recompute_normals", False)
    SMS.set_lod_build_settings(sm, 0, bs)
    # no collision
    SMS.remove_collisions(sm)
    body = sm.get_editor_property("body_setup")
    if body: body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
    sm.post_edit_change() if hasattr(sm, "post_edit_change") else None
    # verify
    md = sm.get_static_mesh_description(0)
    nz = []
    try:
        for vi in range(0, md.get_vertex_instance_count(), 7):
            nz.append(md.get_vertex_instance_normal(unreal.VertexInstanceID(vi)).z)
    except Exception as e: P("  normal read err", e)
    P("  %s tris=%s verts=%s nanite=%s lods=%s simplecol=%s trace=%s normalZ min=%.2f mean=%.2f n=%d" % (n,
      SMS.get_number_verts(sm,0) and sm.get_num_triangles(0) if hasattr(sm,"get_num_triangles") else "?", SMS.get_number_verts(sm, 0),
      sm.get_editor_property("nanite_settings").get_editor_property("enabled"), SMS.get_lod_count(sm),
      SMS.get_simple_collision_count(sm), body.get_editor_property("collision_trace_flag") if body else None,
      min(nz) if nz else -9, sum(nz)/len(nz) if nz else -9, len(nz)))
    P("  bounds", sm.get_bounds().box_extent, sm.get_bounds().origin)
    P("  slots", [(str(s.get_editor_property("material_slot_name")), s.get_editor_property("material_interface").get_path_name()) for s in sm.get_editor_property("static_materials")])
    P("  SAVE", dst, EAL.save_asset(dst, only_if_is_dirty=False))
for nm in shared: P("SAVE MAT", nm, EAL.save_asset(MATD + "/" + nm, only_if_is_dirty=False))
P("H3 BITTI")
