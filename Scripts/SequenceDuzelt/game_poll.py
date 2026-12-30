import unreal
w = None
try:
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
except Exception as e:
    pass
if w is None:
    try:
        w = unreal.UnrealEditorSubsystem().get_game_world()
    except Exception as e: print('noeditor', e)
print('IS_GAME', unreal.SystemLibrary.is_standalone(None) if False else '', 'W', w)
