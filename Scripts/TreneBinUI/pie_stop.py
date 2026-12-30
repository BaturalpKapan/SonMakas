import unreal as u
les = u.get_editor_subsystem(u.LevelEditorSubsystem)
if les.is_in_play_in_editor(): les.editor_request_end_play()
print('TB_STOPPED', [n for n in dir(u) if 'Widget' in n and ('Library' in n or 'Statics' in n or 'Blueprint' in n)])
