import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("WORLD", w.get_path_name() if w else None)
gw = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
print("GAMEWORLD", gw.get_path_name() if gw else None)
print("PIE", unreal.EditorLevelLibrary.get_pie_worlds(False) if hasattr(unreal.EditorLevelLibrary,'get_pie_worlds') else '?')
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
print("NACT", len(sub.get_all_level_actors()))
