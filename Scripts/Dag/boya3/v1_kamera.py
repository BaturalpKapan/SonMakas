import unreal, json
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
B3 = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3'
a = json.load(open(B3 + '/kamera_arg.json'))
if a.get('save'):
    l, r = ues.get_level_viewport_camera_info()
    json.dump(dict(loc=[l.x, l.y, l.z], rot=[r.pitch, r.yaw, r.roll]), open(B3 + '/_eski_kamera.json', 'w'))
ues.set_level_viewport_camera_info(unreal.Vector(*a['loc']), unreal.Rotator(roll=0, pitch=a['rot'][0], yaw=a['rot'][1]))
print('CAM', a)
