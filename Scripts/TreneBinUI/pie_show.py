import unreal as u
gw = u.UnrealEditorSubsystem().get_game_world()
pc = u.GameplayStatics.get_player_controller(gw, 0)
cls = u.load_asset('/Game/UI/WBP_TreneBin').generated_class()
w = u.new_object(cls, pc)
w.set_editor_property('player_context', u.LocalPlayerContext()) if False else None
w.add_to_viewport(50)
print('TB_SHOWN', w.get_name(), w.is_in_viewport())
