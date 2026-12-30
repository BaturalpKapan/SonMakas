import unreal as u
les = u.get_editor_subsystem(u.LevelEditorSubsystem)
print("PIE", les.is_in_play_in_editor())
ues = u.get_editor_subsystem(u.UnrealEditorSubsystem)
print("CAM", ues.get_level_viewport_camera_info())
print("WORLD", ues.get_editor_world().get_name())
acts = u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
for a in acts:
    if isinstance(a, u.Landscape):
        els = a.get_edit_layers_bp()
        info = []
        for i, e in enumerate(els):
            d = {"i": i, "n": str(e.get_name_bp())}
            for p in ("visible", "weightmap_alpha", "alpha_weightmap", "locked"):
                try: d[p] = e.get_editor_property(p)
                except Exception: pass
            info.append(d)
        print("LS", a.get_actor_label(), a.get_package().get_name() if hasattr(a, "get_package") else "", a.get_path_name(), info)
