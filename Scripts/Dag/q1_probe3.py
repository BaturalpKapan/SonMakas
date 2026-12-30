import unreal
AR = unreal.AssetRegistryHelpers.get_asset_registry()
MEL = unreal.MaterialEditingLibrary
for f in ['/Game/Cevre/BrownMud','/Game/Cevre/FarmSoil','/Game/Cevre/LeafyGrass']:
    for a in AR.get_assets_by_path(f, recursive=True):
        print(f, '|', a.asset_name, a.asset_class_path.asset_name)
for n in ['BrownMud','FarmSoil','LeafyGrass']:
    mf = unreal.load_asset('/Game/Cevre/%s/MF_%s' % (n, n))
    print('MF', n, mf)
    for e in MEL.get_material_function_expressions(mf):
        t = type(e).__name__
        if isinstance(e, unreal.MaterialExpressionTextureBase):
            print('  TEX', e.get_name(), t, e.get_editor_property('sampler_source'), e.get_editor_property('sampler_type'), e.get_editor_property('texture').get_path_name() if e.get_editor_property('texture') else None)
        elif isinstance(e, (unreal.MaterialExpressionFunctionOutput, unreal.MaterialExpressionFunctionInput)):
            print('  IO', e.get_name(), t, e.get_editor_property('output_name' if isinstance(e, unreal.MaterialExpressionFunctionOutput) else 'input_name'))
m = unreal.load_asset('/Game/Materials/M_IstasyonZemini')
for e in MEL.get_material_expressions(m):
    x = (e.get_editor_property('material_expression_editor_x'), e.get_editor_property('material_expression_editor_y'))
    extra = ''
    if isinstance(e, unreal.MaterialExpressionMaterialFunctionCall): extra = e.get_editor_property('material_function').get_path_name()
    if isinstance(e, unreal.MaterialExpressionLandscapeLayerBlend): extra = [str(l.get_editor_property('layer_name')) for l in e.get_editor_property('layers')]
    print('EXPR', e.get_name(), x, extra)
print('STATS', MEL.get_statistics(m))
