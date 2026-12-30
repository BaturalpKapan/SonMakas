import unreal
MEL = unreal.MaterialEditingLibrary
P = '/Game/Materials/M_IstasyonZemini'
m = unreal.load_asset(P)
ex = {e.get_name(): e for e in MEL.get_material_expressions(m)}
def wiring():
    out = []
    for e in MEL.get_material_expressions(m):
        for n, s in zip(MEL.get_material_expression_input_names(e), MEL.get_inputs_for_material_expression(m, e)):
            if s: out.append((e.get_name(), n, s.get_name(), MEL.get_input_node_output_name_for_material_expression(e, s)))
    return sorted(out)
before = wiring()
for i, k in enumerate([6, 7, 8]):
    y = 1640 + i * 320
    for nm, x in (('MaterialExpressionMaterialFunctionCall_%d' % k, -1488), ('MaterialExpressionBreakMaterialAttributes_%d' % k, -1168)):
        ex[nm].set_editor_property('material_expression_editor_x', x)
        ex[nm].set_editor_property('material_expression_editor_y', y)
consumed = {w[2] for w in before}
for e in MEL.get_material_expressions(m):
    if e.get_name() not in consumed: print('ROOT(no consumer -> feeds output)', e.get_name())
print('POS', [(k, ex[k].get_editor_property('material_expression_editor_x'), ex[k].get_editor_property('material_expression_editor_y')) for k in sorted(ex) if k[-1] in '678'])
MEL.recompile_material(m)
print('SAVE', unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
print('WIRING_SAME', before == wiring(), len(before))
print('STATS', MEL.get_statistics(m))
