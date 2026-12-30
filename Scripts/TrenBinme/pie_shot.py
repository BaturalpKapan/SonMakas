import unreal
gw = unreal.UnrealEditorSubsystem().get_game_world()
unreal.SystemLibrary.execute_console_command(gw, 'HighResShot 2 filename=C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/TrenBinme/01_pie_player_camera_S1.png')
print('ok')
