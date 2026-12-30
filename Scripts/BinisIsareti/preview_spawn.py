"""Temporarily spawn BP_BinisIsareti next to the train's front door (S1) and take viewport shots.
The actor is tagged and deleted by preview_cleanup.py. Do not save the map."""
import unreal, json, sys
D = 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BinisIsareti/'
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = ues.get_editor_world()
cfg = json.load(open(D + '_cfg.json'))
if cfg['step'] == 'spawn':
    x, y = -18480.0, 8710.0
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 1000), unreal.Vector(x, y, -500),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    z = 157.0
    if hit:
        t = hit.to_tuple(); z = t[4].z + 1.0; print('ground', t[4], t[9].get_name() if t[9] else None)
    loc, rot = ues.get_level_viewport_camera_info()
    json.dump({'loc': [loc.x, loc.y, loc.z], 'rot': [rot.pitch, rot.yaw, rot.roll]}, open(D + '_viewport_before.json', 'w'))
    cls = unreal.EditorAssetLibrary.load_blueprint_class('/Game/Blueprints/BP_BinisIsareti')
    a = eas.spawn_actor_from_class(cls, unreal.Vector(x, y, z), unreal.Rotator(0, 0, 0), transient=True)
    a.tags = ['BinisIsaretiPreview']
    print('spawned', a.get_actor_location())
elif cfg['step'] == 'shot':
    l, r = cfg['cam']
    ues.set_level_viewport_camera_info(unreal.Vector(*l), unreal.Rotator(roll=r[2], pitch=r[0], yaw=r[1]))
    unreal.SystemLibrary.execute_console_command(world, 'HighResShot 1 filename=' + D + cfg['name'])
    print('shot', cfg['name'])
elif cfg['step'] == 'cleanup':
    for a in eas.get_all_level_actors():
        if unreal.Name('BinisIsaretiPreview') in list(a.tags):
            print('destroy', a.get_name(), eas.destroy_actor(a))
    v = json.load(open(D + '_viewport_before.json'))
    ues.set_level_viewport_camera_info(unreal.Vector(*v['loc']), unreal.Rotator(roll=v['rot'][2], pitch=v['rot'][0], yaw=v['rot'][1]))
    print('viewport restored')

