import unreal, json
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts = sub.get_all_level_actors()
p = [a for a in acts if a.get_actor_label() == 'DAG_Tunel_Agzi_Guney'][0]
T = p.get_actor_transform(); Z = p.get_actor_location().z; yaw = p.get_actor_rotation().yaw
top = T.transform_location(unreal.Vector(-500, 0, 0))
rt = unreal.RenderingLibrary.create_render_target2d(world, 400, 400, unreal.TextureRenderTargetFormat.RTF_RGBA32F)
cap = sub.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(top.x, top.y, Z + 3460), unreal.Rotator(roll=0, pitch=-90, yaw=yaw))
c = cap.capture_component2d
c.set_editor_property('texture_target', rt)
c.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_SCENE_DEPTH)
c.set_editor_property('fov_angle', 60.0)
c.capture_scene()
d = [round(q.r, 1) for q in unreal.RenderingLibrary.read_render_target_raw(world, rt, False)]
sub.destroy_actor(cap)
json.dump(d, open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/siyah_depth.json', 'w')); print('ok')
