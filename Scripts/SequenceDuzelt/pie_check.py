import unreal, builtins
gw = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(gw, 0)
vt = pc.get_view_target()
p = builtins._test_player
print('PLAYING', p.is_playing(), 'time', p.get_current_time().time.frame_number.value, 'VT', vt.get_name(), vt.get_actor_location(), 'cam', pc.player_camera_manager.get_camera_location())
