import unreal
AR = unreal.AssetRegistryHelpers.get_asset_registry()
MEL = unreal.MaterialEditingLibrary
mf = unreal.load_asset('/Game/Cevre/Dag/Yuzeyler/MF_Yuzey_DampSand')
exprs = MEL.get_material_function_expressions(mf)
for e in exprs:
    extra = ''
    if isinstance(e, unreal.MaterialExpressionTextureSample):
        t = e.get_editor_property('texture')
        extra = 'TEX=%s src=%s type=%s' % (t.get_path_name() if t else None, e.get_editor_property('sampler_source'), e.get_editor_property('sampler_type'))
    if isinstance(e, unreal.MaterialExpressionFunctionInput):
        extra = 'IN %s %s def=%s usepv=%s' % (e.get_editor_property('input_name'), e.get_editor_property('input_type'), e.get_editor_property('preview_value'), e.get_editor_property('use_preview_value_as_default'))
    if isinstance(e, unreal.MaterialExpressionFunctionOutput):
        extra = 'OUT %s' % e.get_editor_property('output_name')
    if isinstance(e, unreal.MaterialExpressionConstant3Vector): extra = str(e.get_editor_property('constant'))
    if isinstance(e, unreal.MaterialExpressionConstant): extra = str(e.get_editor_property('r'))
    if isinstance(e, unreal.MaterialExpressionComponentMask): extra = 'mask r%s g%s b%s a%s' % tuple(e.get_editor_property(k) for k in ['r','g','b','a'])
    print('E', e.get_name(), type(e).__name__, extra)
    try:
        names = MEL.get_material_expression_input_names(e)
        srcs = MEL.get_inputs_for_material_expression(mf, e) if False else None
    except Exception as ex: print('  ERR', ex)
print('DESC', mf.get_editor_property('description'), mf.get_editor_property('expose_to_library'))
for f in ['/Game/Cevre/Boulder01','/Game/Cevre/RockMossSet','/Game/Cevre/GrassMedium01','/Game/Fab/Megascans/Surfaces/Gravel_on_Soil_rmrkzip0','/Game/Fab/Megascans/Surfaces/Snow_qbArR0','/Game/Cevre/DampSand','/Game/Cevre/Dag/Yuzeyler']:
    for a in AR.get_assets_by_path(f, recursive=True):
        s = ''
        if str(a.asset_class_path.asset_name) == 'Texture2D':
            t = unreal.load_asset(str(a.package_name))
            s = 'cs=%s srgb=%s flipg=%s vt=%s %dx%d addr=%s/%s' % (t.get_editor_property('compression_settings'), t.get_editor_property('srgb'), t.get_editor_property('flip_green_channel'), t.get_editor_property('virtual_texture_streaming'), t.blueprint_get_size_x(), t.blueprint_get_size_y(), t.get_editor_property('address_x'), t.get_editor_property('address_y'))
        print('A', a.package_name, a.asset_class_path.asset_name, s)
