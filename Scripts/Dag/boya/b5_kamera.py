import unreal, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
l = [40800, -64800, 350]; t = [42300, -62300, 0]
dx, dy, dz = t[0]-l[0], t[1]-l[1], t[2]-l[2]
rot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(dz, math.hypot(dx, dy))), yaw=math.degrees(math.atan2(dy, dx)))
print(ues.get_level_viewport_camera_info())
open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya/_eski_kamera.txt','w').write(str(ues.get_level_viewport_camera_info()))
ues.set_level_viewport_camera_info(unreal.Vector(*l), rot)
