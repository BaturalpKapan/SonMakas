import unreal
for n in ('Yamac','Kaya'):
    p = '/Game/Maps/TrainStatiton_sharedassets/%s_LayerInfo' % n
    print(n, unreal.EditorAssetLibrary.does_asset_exist(p))
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Landscape','LandscapeLayerInfoObject')):
    print('LI', a.package_name)
li = unreal.LandscapeLayerInfoObject
print('LI props', [x for x in dir(li) if not x.startswith('_')])
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sub.get_all_level_actors():
    if isinstance(a, unreal.LandscapeProxy):
        mat = a.get_editor_property('landscape_material')
        print('LS', a.get_actor_label(), type(a).__name__, a.get_actor_location(), mat.get_name() if mat else None)
print('LS methods', [x for x in dir(unreal.Landscape) if 'layer' in x.lower() or 'target' in x.lower()])
