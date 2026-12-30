import unreal as u
w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
u.SystemLibrary.execute_console_command(w, 'TRANSACTION UNDO')
print('UNDO_SENT')
