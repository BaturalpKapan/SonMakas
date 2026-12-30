import unreal, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
info = ues.get_level_viewport_camera_info()
print('OLD', info)
open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya/_eski_kamera2.txt', 'w').write(repr([info[1].x, info[1].y, info[1].z, info[2].pitch, info[2].yaw]) if len(info) > 2 else str(info))
hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(53300, -51000, 3000), unreal.Vector(53300, -51000, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
b = hit.to_tuple(); print('HIT', b[4], b[9].get_name() if b[9] else None)
z = b[4].z
open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya/_peron_z.txt', 'w').write(str(z))
l = [53300, -50850, z + 170]; t = [53300, -46500, z - 250]
dx, dy, dz = t[0]-l[0], t[1]-l[1], t[2]-l[2]
rot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(dz, math.hypot(dx, dy))), yaw=math.degrees(math.atan2(dy, dx)))
ues.set_level_viewport_camera_info(unreal.Vector(*l), rot)
print('SET', l, rot)
