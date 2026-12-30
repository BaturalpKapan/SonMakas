import unreal
for c in unreal.ObjectIterator(unreal.GrassInstancedStaticMeshComponent):
    sm = c.get_editor_property("static_mesh")
    print("C", c.get_name(), sm.get_name() if sm else None, c.get_instance_count(), c.is_visible(), c.get_materials())
