import unreal
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for x in range(50700, 55500, 300):
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, -50850, 3000), unreal.Vector(x, -50850, -3000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    if hit is None: print(x, 'none'); continue
    b = hit.to_tuple(); a = b[9]; print(x, round(b[4].z, 1), a.get_actor_label() if a else None)
