import unreal
o = unreal.load_asset('/Game/Maps/TrainStatiton_sharedassets/Yamac_LayerInfo')
print('NAME', o.get_editor_property('layer_name'), o.get_outermost().is_dirty() if hasattr(o.get_outermost(),'is_dirty') else '')
for args in (('SetLayerName', ('Yamac', False)),):
    try: print(o.call_method(*args))
    except Exception as e: print('CALL ERR', e)
print('NAME', o.get_editor_property('layer_name'))
print('ondisk', unreal.EditorAssetLibrary.does_asset_exist('/Game/Maps/TrainStatiton_sharedassets/Yamac_LayerInfo'))
