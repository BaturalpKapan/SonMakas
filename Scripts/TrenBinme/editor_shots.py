import unreal, json
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
cfg = json.load(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/TrenBinme/_shotcfg.json'))
if cfg.get('save'):
    ok, loc, rot = ues.get_level_viewport_camera_info()
    json.dump({'loc':[loc.x,loc.y,loc.z],'rot':[rot.pitch,rot.yaw,rot.roll]}, open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/TrenBinme/_viewport_before.json','w'))
    print('saved', loc, rot)
if cfg.get('cam'):
    l, r = cfg['cam']
    ues.set_level_viewport_camera_info(unreal.Vector(*l), unreal.Rotator(roll=r[2], pitch=r[0], yaw=r[1]))
    print('set', ues.get_level_viewport_camera_info())
if cfg.get('shot'):
    unreal.SystemLibrary.execute_console_command(ues.get_editor_world(), 'HighResShot 2 filename=' + cfg['shot'])
    print('shot')
