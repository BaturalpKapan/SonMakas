# Kamera ayarla + ekran goruntusu. Parametreler: Scripts/Dag/kamera_arg.json
# {"loc":[x,y,z], "look":[x,y,z], "out":"name.png"}  veya {"restore":true}
import unreal, json, os, math
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/'
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
arg = json.load(open(D + 'kamera_arg.json'))
saved = D + 'kamera_eski.json'
if arg.get('restore'):
    if os.path.exists(saved):
        s = json.load(open(saved))
        ues.set_level_viewport_camera_info(unreal.Vector(*s['loc']), unreal.Rotator(*s['rot']))
        os.remove(saved); print('RESTORED', s)
else:
    if not os.path.exists(saved):
        loc, rot = ues.get_level_viewport_camera_info()
        json.dump({'loc': [loc.x, loc.y, loc.z], 'rot': [rot.roll, rot.pitch, rot.yaw]}, open(saved, 'w'))
    l = arg['loc']; t = arg['look']
    dx, dy, dz = t[0]-l[0], t[1]-l[1], t[2]-l[2]
    yaw = math.degrees(math.atan2(dy, dx)); pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    ues.set_level_viewport_camera_info(unreal.Vector(*l), unreal.Rotator(roll=0, pitch=pitch, yaw=yaw))
    if arg.get('out'):
        unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, D + arg['out'])
    print('CAM', l, yaw, pitch)
