import unreal
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
near = []; owners = {}
for c in unreal.ObjectIterator(unreal.GrassInstancedStaticMeshComponent):
    if not c.get_world() or c.get_world().get_name() != world.get_name(): continue
    o, e, r = unreal.SystemLibrary.get_component_bounds(c)
    ow = c.get_owner().get_actor_label() if c.get_owner() else '?'
    owners[ow] = owners.get(ow, 0) + 1
    if abs(o.x - 42000) < 6000 and abs(o.y + 63000) < 6000: near.append((round(o.x), round(o.y), round(e.x), c.get_instance_count(), c.get_editor_property('static_mesh').get_name()))
print(owners); print(near[:10], len(near))
