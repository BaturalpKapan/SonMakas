# Headless LOD generation: StaticMeshEditorSubsystem isn't registered in a commandlet, so use a loose instance
import unreal
EAL = unreal.EditorAssetLibrary
SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem) or unreal.new_object(unreal.StaticMeshEditorSubsystem)
print("SMS", SMS)
for p in EAL.list_assets("/Game/Cevre/Cim", recursive=True):
    sm = unreal.load_asset(p)
    if not isinstance(sm, unreal.StaticMesh):
        continue
    opts = unreal.StaticMeshReductionOptions()
    opts.auto_compute_lod_screen_size = False
    rs = []
    for pct, scr in ((1.0, 1.0), (0.5, 0.35), (0.25, 0.15)):
        s = unreal.StaticMeshReductionSettings(); s.percent_triangles = pct; s.screen_size = scr; rs.append(s)
    opts.reduction_settings = rs
    n = SMS.set_lods(sm, opts)
    print("LOD", sm.get_name(), "set_lods", n, "count", SMS.get_lod_count(sm),
          "tris", [SMS.get_number_verts(sm, i) for i in range(max(SMS.get_lod_count(sm), 0))],
          "nanite", sm.get_editor_property("nanite_settings").enabled,
          "mat", sm.get_material(0).get_name(), "save", EAL.save_asset(p, only_if_is_dirty=False))
