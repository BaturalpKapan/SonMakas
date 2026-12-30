import unreal, math, json
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/'
arg = json.load(open(D + 'q_arg.json'))
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
T = [75970, -40000, 6000]
SHOTS = [([75970 - 22000, -40000 - 22000, 17000], T, 'uzak1', 35.0),
         ([75970 + 22000, -40000 + 22000, 17000], T, 'uzak2', 35.0),
         ([75970 - 6000, -40000 - 4500, 9500], [75970, -40000, 5500], 'yakin', 60.0)]
rt = unreal.RenderingLibrary.create_render_target2d(world, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
for l, t, name, fov in SHOTS:
    dx, dy, dz = t[0]-l[0], t[1]-l[1], t[2]-l[2]
    rot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(dz, math.hypot(dx, dy))), yaw=math.degrees(math.atan2(dy, dx)))
    cap = sub.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(*l), rot)
    c = cap.capture_component2d
    c.set_editor_property('texture_target', rt)
    c.set_editor_property('capture_source', getattr(unreal.SceneCaptureSource, arg.get('src', 'SCS_FINAL_TONE_CURVE_HDR')))
    c.set_editor_property('fov_angle', fov)
    pp = c.get_editor_property('post_process_settings')
    pp.set_editor_property('override_auto_exposure_method', True); pp.set_editor_property('auto_exposure_method', unreal.AutoExposureMethod.AEM_MANUAL)
    pp.set_editor_property('override_auto_exposure_bias', True); pp.set_editor_property('auto_exposure_bias', arg['ev'])
    c.set_editor_property('post_process_settings', pp); c.set_editor_property('post_process_blend_weight', 1.0)
    c.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, D, 'dikis2_%s%s.png' % (name, arg['suffix']))
    sub.destroy_actor(cap)
    print('SHOT', name)
print('LEFT', [a.get_actor_label() for a in sub.get_all_level_actors() if isinstance(a, unreal.SceneCapture2D)])
