import unreal, math
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/'
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts = sub.get_all_level_actors()
spl = [a for a in acts if a.get_actor_label() == 'Baglanti_R_P4'][0].get_components_by_class(unreal.SplineComponent)[0]
W = unreal.SplineCoordinateSpace.WORLD
def P(d, z, o=0):
    p = spl.get_location_at_distance_along_spline(d, W); r = spl.get_right_vector_at_distance_along_spline(d, W)
    return [p.x + r.x * o, p.y + r.y * o, z]
G, K = 35639, 43305
SHOTS = [
 (P(39000, 160), P(41000, 160), 'taban_ici'),
 (P(G + 600, 160), P(G - 600, 140), 'taban_ici_guneye'),     # icten guney agzina bakis (gecis bolgesi)
 (P(K - 600, 160), P(K + 600, 140), 'taban_ici_kuzeye'),
 (P(G - 2200, 300), P(G, 250), 'taban_guney'),
 (P(K + 2200, 300), P(K, 250), 'taban_kuzey'),
 (P(G - 900, 120), P(G + 300, 0), 'taban_guney_yakin'),
 (P(K + 900, 120), P(K - 300, 0), 'taban_kuzey_yakin'),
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
    print('SHOT', D + name + '.png', l, t)
