import unreal as u
bp = u.load_asset('/Game/SM_IstasyonSinyali_Blueprint')
try: print('PARENT', u.BlueprintEditorLibrary.get_blueprint_parent_class(bp) if hasattr(u.BlueprintEditorLibrary,'get_blueprint_parent_class') else 'n/a')
except Exception as e: print('ERR', e)
d = u.AssetRegistryHelpers.get_asset_registry().get_asset_by_object_path('/Game/SM_IstasyonSinyali_Blueprint.SM_IstasyonSinyali_Blueprint')
print('TAG ParentClass', d.get_tag_value('ParentClass'), '| NativeParentClass', d.get_tag_value('NativeParentClass'))
