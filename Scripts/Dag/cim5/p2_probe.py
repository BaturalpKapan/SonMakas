import unreal
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sub.get_all_level_actors():
    if isinstance(a, unreal.LandscapeProxy):
        for h in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
            b = h.bounds if hasattr(h, 'bounds') else None
            o, e, r = unreal.SystemLibrary.get_component_bounds(h)
            print(h.get_editor_property('static_mesh').get_name(), h.get_instance_count(), [round(o.x), round(o.y), round(o.z)], [round(e.x), round(e.y), round(e.z)], h.get_editor_property('instance_end_cull_distance'))
        sm = None
for n in ['SM_Cim_Medium01_A', 'SM_Cim_Medium02_A', 'SM_Cim_Celandine_A', 'SM_GolSazi']:
    for p in ['/Game/Cevre/Cim/', '/Game/Cevre/Gol/']:
        m = unreal.load_asset(p + n) if unreal.EditorAssetLibrary.does_asset_exist(p + n) else None
        if m: bb = m.get_bounding_box(); print(n, p, [round(bb.max.x - bb.min.x), round(bb.max.y - bb.min.y), round(bb.max.z - bb.min.z)])
