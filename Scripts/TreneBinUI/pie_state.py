import unreal as u
print('PIE', u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor())
