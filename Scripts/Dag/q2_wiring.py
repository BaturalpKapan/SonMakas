import unreal
MEL = unreal.MaterialEditingLibrary
P = '/Game/Materials/M_IstasyonZemini'
m = unreal.load_asset(P)
print('DIRTY', unreal.EditorAssetLibrary.list_assets('/Game/Materials', recursive=False) and [p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()] )
for e in MEL.get_material_expressions(m):
    for n, s in zip(MEL.get_material_expression_input_names(e), MEL.get_inputs_for_material_expression(m, e)):
        if s: print('W', e.get_name(), n, '<-', s.get_name(), MEL.get_input_node_output_name_for_material_expression(e, s))
for p in ['MP_BASE_COLOR','MP_ROUGHNESS','MP_NORMAL','MP_OPACITY_MASK']:
    print('PROP', p, MEL.has_material_property_input(m, getattr(unreal.MaterialProperty, p)) if hasattr(MEL,'has_material_property_input') else '?')
for e in MEL.get_material_expressions(m):
    if isinstance(e, unreal.MaterialExpressionLandscapeLayerBlend):
        print('L', e.get_name(), [(str(l.get_editor_property('layer_name')), str(l.get_editor_property('blend_type')), l.get_editor_property('preview_weight')) for l in e.get_editor_property('layers')])
print('BM', m.get_editor_property('blend_mode'), 'MA', m.get_editor_property('use_material_attributes'))
