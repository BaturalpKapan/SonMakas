# generic SceneCapture: reads yakala_arg.json [{name, loc, rot:[pitch,yaw], ortho (0=persp), fov, w, h}]
import unreal, json, math
B3 = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3'
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for s in json.load(open(B3 + '/yakala_arg.json')):
    if 'look' in s:
        l, t = s['loc'], s['look']; dx, dy, dz = t[0]-l[0], t[1]-l[1], t[2]-l[2]
        rot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(dz, math.hypot(dx, dy))), yaw=math.degrees(math.atan2(dy, dx)))
    else:
        rot = unreal.Rotator(roll=0, pitch=s['rot'][0], yaw=s['rot'][1])
    r = unreal.RenderingLibrary.create_render_target2d(world, s['w'], s['h'], unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    cap = sub.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(*s['loc']), rot)
    c = cap.capture_component2d
    c.set_editor_property('texture_target', r)
    c.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_BASE_COLOR)
    if s.get('ortho'):
        c.set_editor_property('projection_type', unreal.CameraProjectionMode.ORTHOGRAPHIC)
        c.set_editor_property('ortho_width', s['ortho'])
    else:
        c.set_editor_property('fov_angle', s.get('fov', 70.0))
    c.capture_scene(); c.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, r, s.get('dir', B3), s['name'] + '.png')
    sub.destroy_actor(cap)
    print('SHOT', s['name'])
print('LEFT', [a.get_actor_label() for a in sub.get_all_level_actors() if isinstance(a, unreal.SceneCapture2D)])
