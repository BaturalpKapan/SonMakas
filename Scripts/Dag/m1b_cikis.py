import unreal
MEL = unreal.MaterialEditingLibrary
m = unreal.load_asset('/Game/Materials/M_IstasyonZemini')
ex = MEL.get_material_expressions(m)
print('N', len(ex), [e.get_name()+':'+type(e).__name__ for e in ex])
for e in ex:
    ins = MEL.get_inputs_for_material_expression(m, e)
    names = MEL.get_material_expression_input_names(e)
    for n, src in zip(names, ins):
        if src: print(e.get_name(), n, '<-', src.get_name(), MEL.get_input_node_output_name_for_material_expression(e, src))
print('OUTNAMES BMA', MEL.get_material_expression_output_names([x for x in ex if isinstance(x, unreal.MaterialExpressionBreakMaterialAttributes)][0]))
