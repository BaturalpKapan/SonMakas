import unreal, math
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya/'
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
SHOTS = [([54600, -50840, 326], [54100, -46800, -60], 'boya2_peron', 75.0),
         ([50770, -50406, 47000], [50770, -50405, 0], 'boya2_ustten', 62.0)]
rt = unreal.RenderingLibrary.create_render_target2d(world, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
rtq = unreal.RenderingLibrary.create_render_target2d(world, 1600, 1600, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
for l, t, name, fov in SHOTS:
    dx, dy, dz = t[0]-l[0], t[1]-l[1], t[2]-l[2]
    rot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(dz, math.hypot(dx, dy))), yaw=math.degrees(math.atan2(dy, dx)))
    cap = sub.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(*l), rot)
    c = cap.capture_component2d
    r = rtq if 'ustten' in name else rt
    c.set_editor_property('texture_target', r)
    c.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_BASE_COLOR)
    c.set_editor_property('fov_angle', fov)
    c.capture_scene(); c.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, r, D, name + '.png')
    sub.destroy_actor(cap)
    print('SHOT', name)
print('LEFT', [a.get_actor_label() for a in sub.get_all_level_actors() if isinstance(a, unreal.SceneCapture2D)])
