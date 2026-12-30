import unreal as u, json, sys, pathlib
P = pathlib.Path(r'C:\Users\TR\Desktop\UnrealProjects\SonMakas\Scripts\MakasKontrol')
ues = u.get_editor_subsystem(u.UnrealEditorSubsystem)
cfg = json.loads((P / '_cam.json').read_text())
if cfg.get('save'):
    res = ues.get_level_viewport_camera_info(); l, r = res[-2], res[-1]
    (P / '_viewport_before.json').write_text(json.dumps({'loc': [l.x, l.y, l.z], 'rot': [r.pitch, r.yaw, r.roll]}))
if cfg.get('restore'):
    b = json.loads((P / '_viewport_before.json').read_text()); cfg['cam'] = [b['loc'], b['rot']]
if cfg.get('cam'):
    l, r = cfg['cam']; ues.set_level_viewport_camera_info(u.Vector(*l), u.Rotator(roll=r[2], pitch=r[0], yaw=r[1]))
if cfg.get('shot'):
    u.SystemLibrary.execute_console_command(ues.get_editor_world(), 'HighResShot 1 filename=' + cfg['shot'])
print('MK_CAM', cfg)
