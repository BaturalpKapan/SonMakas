import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_play_simulate() if False else unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
print('requested')
