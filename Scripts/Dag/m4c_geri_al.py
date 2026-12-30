import unreal
p = '/Game/Maps/TrainStatiton_sharedassets/Yamac_LayerInfo'
o = unreal.load_asset(p)
assert o.get_editor_property('layer_name') == 'None'
import os
f = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Content/Maps/TrainStatiton_sharedassets/Yamac_LayerInfo.uasset'
assert not os.path.exists(f)
print('DEL', unreal.EditorAssetLibrary.delete_loaded_asset(o))
print('exists now', unreal.EditorAssetLibrary.does_asset_exist(p))
print('DIRTY', [x.get_name() for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
