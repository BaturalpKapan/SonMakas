# every-frame-ish SceneCapture at the PIE player camera, then ProfileGPU (PIE viewport doesn't render in background)
import unreal, sys
gw = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
cm = unreal.GameplayStatics.get_player_camera_manager(gw, 0)
pw = unreal.GameplayStatics.get_player_pawn(gw, 0)
camc = pw.get_components_by_class(unreal.CameraComponent)[0]
c = None
for x in pw.get_components_by_class(unreal.SceneCaptureComponent2D): c = x
if c is None:
    c = pw.add_component_by_class(unreal.SceneCaptureComponent2D, True, unreal.Transform(), False)
    c.k2_attach_to_component(camc, '', unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_WORLD, False)
    rt = unreal.RenderingLibrary.create_render_target2d(gw, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA16F)
    c.set_editor_property('texture_target', rt)
    c.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_HDR)
    c.set_editor_property('fov_angle', cm.get_fov_angle())
    c.set_editor_property('capture_every_frame', False)
    c.set_editor_property('capture_on_movement', False)
print('cap at', c.get_world_location(), c.get_world_rotation(), c.get_name())
unreal.SystemLibrary.execute_console_command(gw, 'r.ProfileGPU.ShowUI 0')
S = dict(n=0)
def tick(dt):
    S['n'] += 1
    c.capture_scene()
    if S['n'] == 30: unreal.SystemLibrary.execute_console_command(gw, 'ProfileGPU')
    if S['n'] >= 36: unreal.unregister_slate_post_tick_callback(S['h'])
S['h'] = unreal.register_slate_post_tick_callback(tick)
print('pg armed')
