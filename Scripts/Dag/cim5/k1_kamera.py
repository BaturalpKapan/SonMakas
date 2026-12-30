# save viewport camera (once), put it 1.7 m above ground near the lake, stat unit on
import unreal, json, os, math
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/cim5'
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
if not os.path.exists(D + '/_eski_kamera.json'):
    l, r = ues.get_level_viewport_camera_info()
    json.dump(dict(loc=[l.x, l.y, l.z], rot=[r.pitch, r.yaw, r.roll]), open(D + '/_eski_kamera.json', 'w'))
x, y = -8000.0, -41000.0
hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 20000), unreal.Vector(x, y, -20000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
gz = hit.to_tuple()[4].z if hit else 90.0
print('GROUND', gz, hit.to_tuple()[9].get_name() if hit else None)
loc = unreal.Vector(x, y, gz + 170); tx, ty = -8000.0, -43500.0
pitch = math.degrees(math.atan2(gz - (gz + 170), math.hypot(tx - x, ty - y)))
ues.set_level_viewport_camera_info(loc, unreal.Rotator(roll=0, pitch=pitch, yaw=math.degrees(math.atan2(ty - y, tx - x))))
json.dump(dict(loc=[loc.x, loc.y, loc.z], gz=gz), open(D + '/_olcum_yer.json', 'w'))
unreal.SystemLibrary.execute_console_command(world, 'stat unit')
print('CAM', loc, pitch)
