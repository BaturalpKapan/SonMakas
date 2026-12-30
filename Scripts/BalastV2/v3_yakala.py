# SceneCapture2D (BaseColor) goruntuleri; arg: v3/yakala_arg.json [{name, loc, rot:[pitch,yaw], fov, w, h, src}]
import unreal as u, json
W = 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BalastV2'
sub = u.get_editor_subsystem(u.EditorActorSubsystem)
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
SRC = {'base': u.SceneCaptureSource.SCS_BASE_COLOR, 'final': u.SceneCaptureSource.SCS_FINAL_COLOR_LDR}
for s in json.load(open(W + '/v3/yakala_arg.json')):
    r = u.RenderingLibrary.create_render_target2d(world, s['w'], s['h'], u.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    cap = sub.spawn_actor_from_class(u.SceneCapture2D, u.Vector(*s['loc']), u.Rotator(roll=0, pitch=s['rot'][0], yaw=s['rot'][1]), True)
    c = cap.capture_component2d
    c.set_editor_property('texture_target', r)
    c.set_editor_property('capture_source', SRC[s.get('src', 'base')])
    c.set_editor_property('fov_angle', s.get('fov', 90.0))
    c.capture_scene(); c.capture_scene()
    u.RenderingLibrary.export_render_target(world, r, W + '/shots', s['name'] + '.png')
    sub.destroy_actor(cap)
    print('SHOT', s['name'])
print('LEFT', [a.get_actor_label() for a in sub.get_all_level_actors() if isinstance(a, u.SceneCapture2D)])
