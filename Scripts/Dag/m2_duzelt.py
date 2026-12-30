import unreal
MEL = unreal.MaterialEditingLibrary
m = unreal.load_asset('/Game/Materials/M_IstasyonZemini')
ex = {e.get_name(): e for e in MEL.get_material_expressions(m)}
bc = ex['MaterialExpressionLandscapeLayerBlend_0']; nr = ex['MaterialExpressionLandscapeLayerBlend_2']
mtn = ex['MaterialExpressionBreakMaterialAttributes_0']; rock = ex['MaterialExpressionBreakMaterialAttributes_1']
assert MEL.get_material_expression_input_names(nr) == ['Layer Yamac', 'Layer Kaya']
rg = MEL.create_material_expression(m, unreal.MaterialExpressionLandscapeLayerBlend, -640, 400)
layers = []
for n in ('Yamac', 'Kaya'):
    L = unreal.LayerBlendInput()
    L.set_editor_property('layer_name', n)
    L.set_editor_property('blend_type', unreal.LandscapeLayerBlendType.LB_WEIGHT_BLEND)
    L.set_editor_property('preview_weight', 0.0)
    layers.append(L)
rg.set_editor_property('layers', layers)
print('RG', rg.get_name(), MEL.get_material_expression_input_names(rg))
ok = [
 MEL.connect_material_expressions(mtn, 'Roughness', rg, 'Layer Yamac'),
 MEL.connect_material_expressions(rock, 'Roughness', rg, 'Layer Kaya'),
 MEL.connect_material_property(bc, '', unreal.MaterialProperty.MP_BASE_COLOR),
 MEL.connect_material_property(rg, '', unreal.MaterialProperty.MP_ROUGHNESS),
 MEL.connect_material_property(nr, '', unreal.MaterialProperty.MP_NORMAL),
]
print('CONNECT', ok)
MEL.recompile_material(m)
print('SAVE', unreal.EditorAssetLibrary.save_asset('/Game/Materials/M_IstasyonZemini', only_if_is_dirty=False))
for e in MEL.get_material_expressions(m):
    for n, src in zip(MEL.get_material_expression_input_names(e), MEL.get_inputs_for_material_expression(m, e)):
        if src: print(e.get_name(), n, '<-', src.get_name(), MEL.get_input_node_output_name_for_material_expression(e, src))
print('STATS', MEL.get_statistics(m))
