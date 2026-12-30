# SceneCapture2D ile goruntu (editor arka plandayken viewport cizmedigi icin). Gecici aktor olusturur ve siler.
import unreal, math
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/'
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
SHOTS = [
 ([84914, -44518, 280], [85063, -42323, 450], 'dag_guney_agiz_v2'),
 ([87787, -32884, 280], [87072, -34964, 450], 'dag_kuzey_agiz_v2'),
 ([85620, -39015, 280], [85990, -37600, 280], 'dag_tunel_ici_v2'),
 ([85150, -41700, 250], [85620, -39015, 280], 'dag_tunel_ici_v2b'),
]
rt = unreal.RenderingLibrary.create_render_target2d(world, 1600, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
for l, t, name in SHOTS:
    dx, dy, dz = t[0]-l[0], t[1]-l[1], t[2]-l[2]
    rot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(dz, math.hypot(dx, dy))), yaw=math.degrees(math.atan2(dy, dx)))
    cap = sub.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(*l), rot)
    c = cap.capture_component2d
    c.set_editor_property('texture_target', rt)
    c.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
    c.set_editor_property('fov_angle', 80.0)
    c.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, D, name + '.png')
    sub.destroy_actor(cap)
    print('SHOT', D + name + '.png')
