import unreal as u
c = u.load_class(None, '/Game/SM_IstasyonSinyali_Blueprint.SM_IstasyonSinyali_Blueprint_C')
s = c
while s:
    print('SIGNAL CHAIN', s.get_path_name()); 
    try: s = u.SystemLibrary.get_super_class(s) if hasattr(u.SystemLibrary,'get_super_class') else s.get_super_class()
    except Exception as e: print('  chain err', e); break
print('WBP_TreneBin exists', u.EditorAssetLibrary.does_asset_exist('/Game/UI/WBP_TreneBin'))
ar = u.AssetRegistryHelpers.get_asset_registry()
f = u.ARFilter(class_paths=[u.TopLevelAssetPath('/Script/Engine','Blueprint')], recursive_paths=True, package_paths=['/Game'])
for d in ar.get_assets(f):
    if 'SM_SonMakas_Raybus_Blueprint' in str(d.asset_name):
        bp = d.get_asset(); gc = bp.generated_class()
        print('TRAINBP', bp.get_path_name(), 'gen', gc.get_path_name())
        sds = u.get_engine_subsystem(u.SubobjectDataSubsystem)
        for h in sds.k2_gather_subobject_data_for_blueprint(bp):
            data = u.SubobjectDataBlueprintFunctionLibrary.get_data(h)
            obj = u.SubobjectDataBlueprintFunctionLibrary.get_object(data)
            if obj is None or not isinstance(obj, u.ActorComponent): 
                if obj is not None: print('   ROOT', obj.get_name(), obj.get_class().get_name())
                continue
            tags = [str(t) for t in obj.get_editor_property('component_tags')]
            print('   COMP', obj.get_name(), obj.get_class().get_name(), tags)
