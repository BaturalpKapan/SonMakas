import unreal
gw = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
print('GW', gw)
import builtins
try:
    builtins._test_player.stop(); builtins._test_lsa.destroy_actor()
except Exception as e: print('old', e)
seq = unreal.load_asset('/Game/LevelSequences/LS_MakasAgirCekim')
m = [a for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.Actor) if a.get_class().get_name()=='BP_Makas01_YanHat_C' and a.get_actor_label()=='Halka_M02'][0]
s = unreal.MovieSceneSequencePlaybackSettings()
player, lsa = unreal.LevelSequencePlayer.create_level_sequence_player(gw, seq, s)
lsa.set_binding_by_tag('Makas', [m])
player.play()
pc = unreal.GameplayStatics.get_player_controller(gw, 0)
print('PLAYING', player.is_playing(), 'VT', pc.get_view_target())
import builtins; builtins._test_lsa = lsa; builtins._test_player = player
