import unreal
print('DIRTY_BEFORE', [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()], [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
print('SAVED', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
