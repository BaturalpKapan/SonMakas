# spawn an every-frame SceneCapture at the measuring spot (label CIM5_OLCUM)
import unreal, json, math
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/cim5'
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for a in sub.get_all_level_actors():
    if a.get_actor_label() == 'CIM5_OLCUM': sub.destroy_actor(a)
p = json.load(open(D + '/_olcum_yer.json'))
l = p['loc']; dx, dy = 0, -2500
rot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(-170, 2500)), yaw=math.degrees(math.atan2(dy, dx)))
rt = unreal.RenderingLibrary.create_render_target2d(world, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA16F)
cap = sub.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(*l), rot)
cap.set_actor_label('CIM5_OLCUM')
c = cap.capture_component2d
c.set_editor_property('texture_target', rt)
c.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_HDR)
c.set_editor_property('fov_angle', 90.0)
c.set_editor_property('capture_every_frame', True)
unreal.SystemLibrary.execute_console_command(None, 'r.ProfileGPU.ShowUI 0')
print('cap on')
