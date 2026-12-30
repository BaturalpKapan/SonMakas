import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print('WORLD', w.get_path_name() if w else None, len(unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()))
