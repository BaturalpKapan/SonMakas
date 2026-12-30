# Capture a grass spot to cim_test.png via a temporary SceneCapture2D, then remove it
import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
target = None
cnt = 0
for c in unreal.ObjectIterator(unreal.GrassInstancedStaticMeshComponent):
    sm = c.get_editor_property("static_mesh")
    if sm and sm.get_name().startswith("SM_Cim_Medium") and c.get_world().get_name() == world.get_name():
        org, ext, r = unreal.SystemLibrary.get_component_bounds(c)
        cnt += 1
        if target is None and ext.x > 10:
            target = org - unreal.Vector(0, 0, ext.z * 0.5)
            print("GRASS", c.get_name(), sm.get_name(), org, ext)
print("GRASS COMPS", cnt)
if target:
    def ground(x, y):
        h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 50000), unreal.Vector(x, y, -50000),
                                                  unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
        return h.to_tuple()[4] if h else None
    g = ground(target.x, target.y)
    print("GROUND", g)
    if g: target = g + unreal.Vector(0, 0, 20)
    loc = target + unreal.Vector(-300, 0, 100)
    rot = unreal.MathLibrary.find_look_at_rotation(loc, target)
    cap = EAS.spawn_actor_from_class(unreal.SceneCapture2D, loc, rot)
    rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    cc = cap.get_editor_property("capture_component2d")
    cc.set_editor_property("texture_target", rt)
    cc.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    cc.set_editor_property("fov_angle", 60.0)
    for src, fn in ((unreal.SceneCaptureSource.SCS_BASE_COLOR, "cim_test_basecolor.png"),
                    (unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR, "cim_test.png")):
        cc.set_editor_property("capture_source", src)
        cc.capture_scene(); cc.capture_scene()
        unreal.RenderingLibrary.export_render_target(world, rt, "C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/cim", fn)
    print("DESTROY", EAS.destroy_actor(cap))
