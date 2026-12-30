import unreal
gw = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
if not gw: print('NOPIE')
else:
    pc = unreal.GameplayStatics.get_player_controller(gw, 0)
    vt = pc.get_view_target()
    tr = [a for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.Actor) if a.get_class().get_name()=='SM_SonMakas_Raybus_Blueprint_C']
    lsas = [a.get_name()+':'+str(a.sequence_player.is_playing()) for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.LevelSequenceActor)]
    print('T', round(unreal.GameplayStatics.get_real_time_seconds(gw),1), 'dil', round(unreal.GameplayStatics.get_global_time_dilation(gw),3), 'VT', vt.get_name(), 'train', [ (round(t.get_actor_location().x), round(t.get_actor_location().y)) for t in tr], 'LSA', lsas)
