import unreal
gw = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(gw, 0)
cm = unreal.GameplayStatics.get_player_camera_manager(gw, 0)
loc = cm.get_camera_location(); rot = cm.get_camera_rotation()
print("CAM", loc, rot, "fov", cm.get_fov_angle())
vt = pc.get_view_target(); print("VIEWTARGET", vt.get_name(), vt.get_class().get_name())
pw = pc.get_controlled_pawn(); print("PAWN", pw.get_name() if pw else None, pw.get_class().get_path_name() if pw else None, pw.get_actor_location() if pw else None)
hit = unreal.SystemLibrary.line_trace_single(gw, loc, loc - unreal.Vector(0,0,100000), unreal.TraceTypeQuery.ECC_VISIBILITY, False, [], unreal.DrawDebugTrace.NONE, True)
print("GROUNDBELOW", hit.to_tuple()[4] if hit.to_tuple()[0] else "miss", hit.to_tuple())
fwd = rot.get_forward_vector()
h2 = unreal.SystemLibrary.line_trace_single(gw, loc, loc + fwd*200000, unreal.TraceTypeQuery.ECC_VISIBILITY, False, [], unreal.DrawDebugTrace.NONE, True)
print("CENTERHIT", h2.to_tuple())
for a in [vt] + ([pw] if pw and pw != vt else []):
    for c in a.get_components_by_class(unreal.SpringArmComponent):
        print("ARM", a.get_name(), c.get_name(), "len", c.target_arm_length, "relrot", c.relative_rotation, "worldrot", c.get_world_rotation(), "usePawnCtrl", c.use_pawn_control_rotation, "abs", c.get_editor_property("using_absolute_rotation") if False else '', "socketoff", c.socket_offset, "targetoff", c.target_offset)
    for c in a.get_components_by_class(unreal.CameraComponent):
        print("CAMCOMP", a.get_name(), c.get_name(), c.field_of_view, c.get_world_location(), c.get_world_rotation(), "relloc", c.relative_location, "relrot", c.relative_rotation)
