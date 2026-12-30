import unreal, math, json
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/'
ev = json.load(open(D + 'v/v7_arg.json'))['ev']
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for t in unreal.EditorAssetLibrary.list_assets('/Game/Cevre', recursive=True):
    o = None
unreal.SystemLibrary.execute_console_command(world, 'r.Streaming.FullyLoadUsedTextures')
Z = 40000.0
l = [-4300, 0, Z + 1500]; t = [0, 0, Z]
dx, dy, dz = t[0]-l[0], t[1]-l[1], t[2]-l[2]
rot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(dz, math.hypot(dx, dy))), yaw=math.degrees(math.atan2(dy, dx)))
rt = unreal.RenderingLibrary.create_render_target2d(world, 2400, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
cap = sub.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(*l), rot)
c = cap.capture_component2d
c.set_editor_property('texture_target', rt); c.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
c.set_editor_property('fov_angle', 62.0)
pp = c.get_editor_property('post_process_settings')
pp.set_editor_property('override_auto_exposure_method', True); pp.set_editor_property('auto_exposure_method', unreal.AutoExposureMethod.AEM_MANUAL)
pp.set_editor_property('override_auto_exposure_bias', True); pp.set_editor_property('auto_exposure_bias', ev)
c.set_editor_property('post_process_settings', pp); c.set_editor_property('post_process_blend_weight', 1.0)
c.capture_scene(); c.capture_scene()
unreal.RenderingLibrary.export_render_target(world, rt, D, 'yuzeyler_onizleme.png')
sub.destroy_actor(cap); print('SHOT ok')
