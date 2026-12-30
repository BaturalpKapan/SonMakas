import unreal
dirty = [d for d in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages() if d.get_name().startswith('/Game/Cevre/Dag/')]
print('SAVE_ASSETS', unreal.EditorLoadingAndSavingUtils.save_packages(dirty, True), [d.get_name() for d in dirty])
print('SAVE_MAP', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
print('STILL_DIRTY', [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()], [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
print('EK', [(a.get_actor_label(), str(a.get_folder_path())) for a in sub.get_all_level_actors() if 'Balast_Ek' in a.get_actor_label()])
print('CAPS', [a.get_actor_label() for a in sub.get_all_level_actors() if isinstance(a, unreal.SceneCapture2D)])
