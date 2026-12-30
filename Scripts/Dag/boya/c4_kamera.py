import unreal, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
l = [54600, -50840, 326]; t = [54100, -46800, -60]
dx, dy, dz = t[0]-l[0], t[1]-l[1], t[2]-l[2]
rot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(dz, math.hypot(dx, dy))), yaw=math.degrees(math.atan2(dy, dx)))
ues.set_level_viewport_camera_info(unreal.Vector(*l), rot); print('SET')
