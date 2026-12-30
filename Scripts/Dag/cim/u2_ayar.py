# Step 2b: texture + static mesh settings
import unreal
EAL = unreal.EditorAssetLibrary
SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
HEADLESS = SMS is None
if HEADLESS:
    SMS = unreal.EditorStaticMeshLibrary
print("SMS", SMS, "HEADLESS", HEADLESS)
G = "/Game/Cevre/Cim"
for key in ("Medium01", "Medium02", "Celandine"):
    for short in "DANR":
        t = unreal.load_asset(f"{G}/Materials/Textures/T_Cim_{key}_{short}")
        if short == "D":
            t.set_editor_property("srgb", True)
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_DEFAULT)
        elif short == "A":
            t.set_editor_property("srgb", False)
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_GRAYSCALE)
        elif short == "N":
            t.set_editor_property("srgb", False)
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
            t.set_editor_property("flip_green_channel", True)
            t.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP)
        else:
            t.set_editor_property("srgb", False)
            t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        print("TEX", t.get_name(), t.get_editor_property("compression_settings"), t.get_editor_property("srgb"),
              t.blueprint_get_size_x(), t.blueprint_get_size_y())

for p in EAL.list_assets(G, recursive=True):
    sm = unreal.load_asset(p)
    if not isinstance(sm, unreal.StaticMesh):
        continue
    ns = sm.get_editor_property("nanite_settings")
    ns.enabled = False
    sm.set_editor_property("nanite_settings", ns)
    SMS.remove_collisions(sm)
    opts = unreal.EditorScriptingMeshReductionOptions() if HEADLESS else unreal.StaticMeshReductionOptions()
    opts.auto_compute_lod_screen_size = False
    rs = []
    for pct, scr in ((1.0, 1.0), (0.5, 0.35), (0.25, 0.15)):
        s = unreal.EditorScriptingMeshReductionSettings() if HEADLESS else unreal.StaticMeshReductionSettings()
        s.percent_triangles = pct
        s.screen_size = scr
        rs.append(s)
    opts.reduction_settings = rs
    n = SMS.set_lods(sm, opts)
    b = sm.get_bounding_box()
    sz = b.max - b.min
    tris = [SMS.get_number_triangles(sm, i) for i in range(SMS.get_lod_count(sm))] if hasattr(SMS, "get_number_triangles") else "?"
    print("SM", sm.get_name(), "lods", n, "tris", tris, "size_cm", round(sz.x, 1), round(sz.y, 1), round(sz.z, 1),
          "mats", [str(m.get_editor_property("material_slot_name")) for m in sm.get_editor_property("static_materials")])
