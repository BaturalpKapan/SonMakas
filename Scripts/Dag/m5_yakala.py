import unreal, json
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/'
cfg = json.load(open(D + 'c8_cfg.json'))
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(80000, -40000, 200000), unreal.Vector(80000, -40000, -200000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
t = hit.to_tuple(); gz = t[4].z if t[0] else 0.0
print('GROUND', t[0], gz, t[9].get_actor_label() if t[9] else None)
tgt = unreal.Vector(80000, -40000, gz)
cam = unreal.Vector(80000 - 14000, -40000 + 14000, gz + 14000)
rot = unreal.MathLibrary.find_look_at_rotation(cam, tgt)
rt = unreal.RenderingLibrary.create_render_target2d(world, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
for name, src in (('mat_sonra', unreal.SceneCaptureSource.SCS_BASE_COLOR),):
    cap = sub.spawn_actor_from_class(unreal.SceneCapture2D, cam, rot)
    c = cap.capture_component2d
    c.set_editor_property('texture_target', rt); c.set_editor_property('capture_source', src); c.set_editor_property('fov_angle', 70.0)
    if False:
     pp = c.get_editor_property('post_process_settings')
     pp.set_editor_property('override_auto_exposure_method', True); pp.set_editor_property('auto_exposure_method', unreal.AutoExposureMethod.AEM_MANUAL)
     pp.set_editor_property('override_auto_exposure_bias', True); pp.set_editor_property('auto_exposure_bias', cfg['bias'])
     for k in ('camera_iso', 'camera_shutter_speed', 'depth_of_field_fstop'):
         pp.set_editor_property('override_' + k, True); pp.set_editor_property(k, cfg[k])
     pp.set_editor_property('auto_exposure_apply_physical_camera_exposure', True); pp.set_editor_property('override_auto_exposure_apply_physical_camera_exposure', True)
     c.set_editor_property('post_process_settings', pp); c.set_editor_property('post_process_blend_weight', 1.0)
    c.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, D, name + '.png')
    sub.destroy_actor(cap); print('SHOT', name)
print('LEFT', [a.get_actor_label() for a in sub.get_all_level_actors() if isinstance(a, unreal.SceneCapture2D)])
