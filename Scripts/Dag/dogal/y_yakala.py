# SceneCapture2D BaseColor shots; arg y_arg.json {"dir":..., "suffix":..., "shots":[{name, loc, rot:[pitch,yaw], fov, w, h}]}
import unreal as u, json
a = json.load(open('C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/dogal/y_arg.json'))
sub = u.get_editor_subsystem(u.EditorActorSubsystem)
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for s in a['shots']:
    r = u.RenderingLibrary.create_render_target2d(world, s['w'], s['h'], u.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    cap = sub.spawn_actor_from_class(u.SceneCapture2D, u.Vector(*s['loc']), u.Rotator(roll=0, pitch=s['rot'][0], yaw=s['rot'][1]), True)
    c = cap.capture_component2d
    c.set_editor_property('texture_target', r)
    c.set_editor_property('capture_source', u.SceneCaptureSource.SCS_BASE_COLOR)
    c.set_editor_property('fov_angle', s.get('fov', 90.0))
    c.capture_scene(); c.capture_scene()
    u.RenderingLibrary.export_render_target(world, r, a['dir'], s['name'] + '_' + a['suffix'] + '.png')
    sub.destroy_actor(cap)
    print('SHOT', s['name'])
print('LEFT', [x.get_actor_label() for x in sub.get_all_level_actors() if isinstance(x, u.SceneCapture2D)])
