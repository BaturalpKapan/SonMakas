import unreal
EAL = unreal.EditorAssetLibrary
for p in EAL.list_assets("/Game/Cevre/Cim", recursive=True):
    sm = unreal.load_asset(p)
    if isinstance(sm, unreal.StaticMesh):
        try:
            sms = sm.get_editor_property("source_models")
            print("SRC", sm.get_name(), [round(s.get_editor_property("screen_size").get_editor_property("default"), 3) for s in sms],
                  "auto", sm.get_editor_property("auto_compute_lod_screen_size") if hasattr(sm, "get_editor_property") else "?")
        except Exception as e:
            print("ERR", sm.get_name(), e)
