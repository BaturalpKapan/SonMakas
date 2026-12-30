import unreal, sys
# args via env file
import json
cfg = json.load(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/TrenBinme/_shotcfg.json'))
gw = unreal.UnrealEditorSubsystem().get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
if cfg.get('move'):
    x,y,z = cfg['move']; pawn.set_actor_location(unreal.Vector(x,y,z), False, True)
    print('moved', pawn.get_actor_location())
if cfg.get('shot'):
    pcm = unreal.GameplayStatics.get_player_camera_manager(gw, 0)
    print('cam', pcm.get_camera_location(), pcm.get_camera_rotation())
    unreal.SystemLibrary.execute_console_command(gw, 'HighResShot 2 filename=' + cfg['shot'])
