import unreal
AR = unreal.AssetRegistryHelpers.get_asset_registry()
MEL = unreal.MaterialEditingLibrary
for f in ['/Game/Cevre/Boulder01','/Game/Cevre/RockMossSet','/Game/Cevre/GrassMedium01','/Game/Fab/Megascans/Surfaces/Gravel_on_Soil_rmrkzip0','/Game/Fab/Megascans/Surfaces/Snow_qbArR0','/Game/Cevre/DampSand','/Game/Cevre/Dag/Yuzeyler']:
    for a in AR.get_assets_by_path(f, recursive=True):
        print(f, '|', a.asset_name, a.asset_class_path.asset_name)
for t in ['/Game/Cevre/DampSand/damp_sand_diff_4k','/Game/Cevre/GrayRocks/gray_rocks_nor_gl_4k']:
    print(t, unreal.load_asset(t).get_editor_property('virtual_texture_streaming'))
mf = unreal.load_asset('/Game/Cevre/Dag/Yuzeyler/MF_Yuzey_DampSand')
for e in MEL.get_material_function_expressions(mf):
    if isinstance(e, unreal.MaterialExpressionTextureSample):
        print('SAMPLER', e.get_name(), e.get_editor_property('sampler_source'), e.get_editor_property('sampler_type'))
m = unreal.load_asset('/Game/Materials/M_IstasyonZemini')
for e in MEL.get_material_expressions(m):
    x = (e.get_editor_property('material_expression_editor_x'), e.get_editor_property('material_expression_editor_y'))
    extra = ''
    if isinstance(e, unreal.MaterialExpressionMaterialFunctionCall): extra = e.get_editor_property('material_function').get_path_name()
    if isinstance(e, unreal.MaterialExpressionLandscapeLayerBlend): extra = [str(l.get_editor_property('layer_name')) for l in e.get_editor_property('layers')]
    print('EXPR', e.get_name(), x, extra, MEL.get_material_expression_input_names(e))
    for n, src in zip(MEL.get_material_expression_input_names(e), MEL.get_inputs_for_material_expression(m, e)):
        if src: print('   ', n, '<-', src.get_name(), MEL.get_input_node_output_name_for_material_expression(e, src))
print('STATS', MEL.get_statistics(m))
