# Transient SceneCapture (BaseColor) straight down, ~6 m wide, to check tile repeat. Actor destroyed after.
import unreal as u
W='C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BalastV2/katman_onizleme'
sub=u.get_editor_subsystem(u.EditorActorSubsystem)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for name,xy in [('yakala_A',(-18800,-6500)),('yakala_B',(-13176,-38921))]:
    hit=u.SystemLibrary.line_trace_single(world,u.Vector(xy[0],xy[1],20000),u.Vector(xy[0],xy[1],-20000),u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[],u.DrawDebugTrace.NONE,True)
    z=hit.to_tuple()[4].z if hit else 0
    r=u.RenderingLibrary.create_render_target2d(world,1024,1024,u.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    cap=sub.spawn_actor_from_class(u.SceneCapture2D,u.Vector(xy[0],xy[1],z+300),u.Rotator(roll=0,pitch=-90,yaw=0),True)
    c=cap.capture_component2d
    c.set_editor_property('projection_type',u.CameraProjectionMode.ORTHOGRAPHIC)
    c.set_editor_property('ortho_width',600.0)
    c.set_editor_property('texture_target',r)
    c.set_editor_property('capture_source',u.SceneCaptureSource.SCS_BASE_COLOR)
    c.capture_scene(); c.capture_scene()
    u.RenderingLibrary.export_render_target(world,r,W,name+'.png')
    sub.destroy_actor(cap)
    print(name,z)
print('LEFT',[a.get_actor_label() for a in sub.get_all_level_actors() if isinstance(a,u.SceneCapture2D)])
