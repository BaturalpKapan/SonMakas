import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Landscape', 'LandscapeGrassType')):
    print('LGT', a.package_name)
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
c = unreal.Vector(-8000, -41000, 0)
for a in sub.get_all_level_actors():
    if isinstance(a, unreal.LandscapeProxy):
        comps = a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
        near = {}
        for h in comps:
            o, e = h.get_component_bounds() if hasattr(h, 'get_component_bounds') else (None, None)
            sm = h.get_editor_property('static_mesh')
            n = sm.get_name() if sm else None
            near[n] = near.get(n, 0) + 1
        if comps: print(a.get_actor_label(), len(comps), near)
    elif isinstance(a, unreal.InstancedFoliageActor):
        comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
        print('IFA', a.get_actor_label(), [(h.get_editor_property('static_mesh').get_name(), h.get_instance_count()) for h in comps][:20])
