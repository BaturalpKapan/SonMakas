import unreal
print('ENUM', [x for x in dir(unreal.LandscapeTargetLayerBlendMethod) if x.isupper()])
at = unreal.AssetToolsHelpers.get_asset_tools()
D = '/Game/Maps/TrainStatiton_sharedassets'
for n in ('Yamac','Kaya'):
    p = D + '/%s_LayerInfo' % n
    if unreal.EditorAssetLibrary.does_asset_exist(p):
        print('EXISTS', p); continue
    try:
        o = at.create_asset('%s_LayerInfo' % n, D, unreal.LandscapeLayerInfoObject, None)
    except Exception as e:
        print('CREATE ERR', e); o = None
    print('CREATED', o)
    if not o: continue
    o.set_editor_property('layer_name', n)
    o.set_editor_property('blend_method', unreal.LandscapeTargetLayerBlendMethod.FINAL_WEIGHT_BLENDING)
    print(n, o.get_editor_property('layer_name'), o.get_editor_property('blend_method'))
    print('SAVE', unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False))
