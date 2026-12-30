import unreal, json
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/'
cfg = json.load(open(D + 'c8_cfg.json'))
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
rt = unreal.RenderingLibrary.create_render_target2d(world, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
for name, loc, rot, fov in [('dikis_sonra', unreal.Vector(61000, -40500, 15500), unreal.Rotator(roll=0, pitch=-42, yaw=0), 75.0),
                            ('dikis_sonra_ustten', unreal.Vector(76000, -40500, 26000), unreal.Rotator(roll=0, pitch=-90, yaw=0), 60.0)]:
    cap = sub.spawn_actor_from_class(unreal.SceneCapture2D, loc, rot)
    c = cap.capture_component2d
    c.set_editor_property('texture_target', rt)
    c.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_BASE_COLOR)
    c.set_editor_property('fov_angle', fov)
    c.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, D, name + '.png')
    sub.destroy_actor(cap)
    print('SHOT', name)
print('LEFT', [a.get_actor_label() for a in sub.get_all_level_actors() if isinstance(a, unreal.SceneCapture2D)])
