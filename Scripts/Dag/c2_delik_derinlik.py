import unreal, json
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts = sub.get_all_level_actors()
LS = [a for a in acts if isinstance(a, (unreal.Landscape, unreal.LandscapeProxy))]
for a in sub.get_all_level_actors():
    if isinstance(a, unreal.SceneCapture2D) and a.get_actor_location().z > 5000: print('DEL', a.get_actor_label()); sub.destroy_actor(a)
N = 400; OW = 5000.0; CAMZ = 6000.0
out = {}
for lab in ['DAG_Tunel_Agzi_Guney', 'DAG_Tunel_Agzi_Kuzey']:
    p = [a for a in acts if a.get_actor_label() == lab][0]
    T = p.get_actor_transform(); L = p.get_actor_location(); yaw = p.get_actor_rotation().yaw
    c0 = T.transform_location(unreal.Vector(-700, 0, 0))   # center 7 m in front
    rt = unreal.RenderingLibrary.create_render_target2d(world, N, N, unreal.TextureRenderTargetFormat.RTF_RGBA32F)
    cap = sub.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(c0.x, c0.y, L.z + CAMZ), unreal.Rotator(roll=0, pitch=-90, yaw=yaw))
    c = cap.capture_component2d
    c.set_editor_property('texture_target', rt)
    c.set_editor_property('projection_type', unreal.CameraProjectionMode.ORTHOGRAPHIC)
    c.set_editor_property('ortho_width', OW)
    c.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_SCENE_DEPTH)
    c.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
    for a in LS: c.show_only_actor_components(a, True)
    c.capture_scene()
    px = unreal.RenderingLibrary.read_render_target_raw(world, rt, False)
    d = [round(q.r, 1) for q in px]
    sub.destroy_actor(cap)
    out[lab] = {'c0': [c0.x, c0.y], 'yaw': yaw, 'N': N, 'OW': OW, 'CAMZ': CAMZ, 'depth': d}
    print(lab, len(d), min(d), max(d))
json.dump(out, open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/delik_derinlik.json', 'w'))
