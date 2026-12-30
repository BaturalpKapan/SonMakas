import unreal, json
cfg = json.load(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/TrenBinme/_camcfg.json'))
gw = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
if 'move' in cfg: pawn.set_actor_location(unreal.Vector(*cfg['move']), False, True)
arm = pawn.get_components_by_class(unreal.SpringArmComponent)[0]
cam = pawn.get_components_by_class(unreal.CameraComponent)[0]
if 'arm' in cfg:
    L,p,y = cfg['arm']
    arm.set_editor_property('target_arm_length', L)
    arm.set_editor_property('enable_camera_lag', False)
    arm.set_world_rotation(unreal.Rotator(roll=0,pitch=p,yaw=y), False, True)
    cam.set_relative_location(unreal.Vector(0,0,0), False, True)
    cam.set_relative_rotation(unreal.Rotator(0,0,0), False, True)
    if 'fov' in cfg: cam.set_field_of_view(cfg['fov'])
if 'shot' in cfg:
    pcm = unreal.GameplayStatics.get_player_camera_manager(gw, 0)
    print('cam', pcm.get_camera_location(), pcm.get_camera_rotation())
    unreal.SystemLibrary.execute_console_command(gw, 'HighResShot 2 filename=' + cfg['shot'])
print('ok')
