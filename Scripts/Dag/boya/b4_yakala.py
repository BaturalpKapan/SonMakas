import unreal, math
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya/'
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
SHOTS = [([58000, -64000, 16000], [76000, -40000, 2500], 'boya_dikis_dag', 50.0, 'SCS_BASE_COLOR'),
         ([96000, -60000, 14000], [74000, -40000, 2500], 'boya_dikis_dag_dogudan', 50.0, 'SCS_BASE_COLOR'),
         ([40800, -64800, 350], [42300, -62300, 0], 'boya_cim_duz', 70.0, 'SCS_BASE_COLOR'),
         ([42000, -70000, 2500], [46000, -62000, 0], 'boya_cim_duz_genis', 70.0, 'SCS_BASE_COLOR'),
         ([50770, -50406, 47000], [50770, -50405, 0], 'boya_ustten_L3', 62.0, 'SCS_BASE_COLOR')]
rt = unreal.RenderingLibrary.create_render_target2d(world, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
rtq = unreal.RenderingLibrary.create_render_target2d(world, 1600, 1600, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
for l, t, name, fov, src in SHOTS:
    dx, dy, dz = t[0]-l[0], t[1]-l[1], t[2]-l[2]
    rot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(dz, math.hypot(dx, dy))), yaw=math.degrees(math.atan2(dy, dx)))
    cap = sub.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(*l), rot)
    c = cap.capture_component2d
    r = rtq if 'ustten' in name else rt
    c.set_editor_property('texture_target', r)
    c.set_editor_property('capture_source', getattr(unreal.SceneCaptureSource, src))
    c.set_editor_property('fov_angle', fov)
    pp = c.get_editor_property('post_process_settings')
    pp.set_editor_property('override_auto_exposure_method', True); pp.set_editor_property('auto_exposure_method', unreal.AutoExposureMethod.AEM_MANUAL)
    pp.set_editor_property('override_auto_exposure_bias', True); pp.set_editor_property('auto_exposure_bias', 15)
    c.set_editor_property('post_process_settings', pp); c.set_editor_property('post_process_blend_weight', 1.0)
    c.capture_scene(); c.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, r, D, name + '.png')
    sub.destroy_actor(cap)
    print('SHOT', name)
n=0
for c in unreal.ObjectIterator(unreal.GrassInstancedStaticMeshComponent):
    if c.get_world() and c.get_world().get_name()==world.get_name(): n+=1
print('GRASSCOMPS', n)
print('LEFT', [a.get_actor_label() for a in sub.get_all_level_actors() if isinstance(a, unreal.SceneCapture2D)])
