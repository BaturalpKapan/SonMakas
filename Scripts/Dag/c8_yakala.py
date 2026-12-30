import unreal, math, sys, json
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/'
cfg = json.load(open(D + 'c8_cfg.json'))
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts = sub.get_all_level_actors()
rt = unreal.RenderingLibrary.create_render_target2d(world, 1600, 1600, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
for lab, tag in [('DAG_Tunel_Agzi_Guney', 'guney'), ('DAG_Tunel_Agzi_Kuzey', 'kuzey')]:
    p = [a for a in acts if a.get_actor_label() == lab][0]
    T = p.get_actor_transform(); Z = p.get_actor_location().z; yaw = p.get_actor_rotation().yaw
    tgt = T.transform_location(unreal.Vector(-300, 0, 300))
    shots = []
    top = T.transform_location(unreal.Vector(-500, 0, 0))
    shots.append(('ustten_' + tag, unreal.Vector(top.x, top.y, Z + 3460), unreal.Rotator(roll=0, pitch=-90, yaw=yaw)))
    e = T.transform_location(unreal.Vector(-300 - 2900, 0, 300))
    shots.append(('egik_' + tag, unreal.Vector(e.x, e.y, Z + 300 + 3450), unreal.Rotator(roll=0, pitch=-50, yaw=yaw)))
    for name, loc, rot in shots:
        cap = sub.spawn_actor_from_class(unreal.SceneCapture2D, loc, rot)
        c = cap.capture_component2d
        c.set_editor_property('texture_target', rt)
        c.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_BASE_COLOR)
        c.set_editor_property('fov_angle', 60.0)
        pp = c.get_editor_property('post_process_settings')
        pp.set_editor_property('override_auto_exposure_method', True)
        pp.set_editor_property('auto_exposure_method', unreal.AutoExposureMethod.AEM_MANUAL)
        pp.set_editor_property('override_auto_exposure_bias', True)
        pp.set_editor_property('auto_exposure_bias', cfg['bias'])
        for k in ('camera_iso', 'camera_shutter_speed', 'depth_of_field_fstop'):
            pp.set_editor_property('override_' + k, True); pp.set_editor_property(k, cfg[k])
        pp.set_editor_property('auto_exposure_apply_physical_camera_exposure', True); pp.set_editor_property('override_auto_exposure_apply_physical_camera_exposure', True)
        c.set_editor_property('post_process_settings', pp)
        c.set_editor_property('post_process_blend_weight', 1.0)
        c.capture_scene()
        unreal.RenderingLibrary.export_render_target(world, rt, D, name + '.png')
        sub.destroy_actor(cap)
        print('SHOT', name)
print('LEFT', [a.get_actor_label() for a in sub.get_all_level_actors() if isinstance(a, unreal.SceneCapture2D)])
