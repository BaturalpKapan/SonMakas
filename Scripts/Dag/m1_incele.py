import unreal
MEL = unreal.MaterialEditingLibrary
m = unreal.load_asset('/Game/Materials/M_IstasyonZemini')
print('DIRTY', m.get_outermost().is_dirty() if hasattr(m.get_outermost(),'is_dirty') else '?')
print('BLEND', m.get_editor_property('blend_mode'))
exprs = [e for e in unreal.ObjectIterator(unreal.MaterialExpression) if e.get_outer() == m]
print('N', len(exprs))
def feeds(e):
    out = []
    try:
        ins = MEL.get_inputs_for_material_expression(m, e)
    except Exception as ex:
        return 'ERR %s' % ex
    for i, src in enumerate(ins):
        if src:
            try: on = MEL.get_input_node_output_name(e, i)
            except Exception: on=''
            out.append((i, src.get_name(), on))
    return out
for e in exprs:
    line = '%s [%s] pos=(%d,%d)' % (e.get_name(), type(e).__name__, e.get_editor_property('material_expression_editor_x'), e.get_editor_property('material_expression_editor_y'))
    if isinstance(e, unreal.MaterialFunctionCallExpression) if hasattr(unreal,'MaterialFunctionCallExpression') else False: pass
    try:
        mf = e.get_editor_property('material_function'); line += ' MF=' + (mf.get_name() if mf else 'None')
    except Exception: pass
    if isinstance(e, unreal.MaterialExpressionLandscapeLayerBlend):
        for L in e.get_editor_property('layers'):
            line += '\n    layer %s %s pw=%s' % (L.get_editor_property('layer_name'), L.get_editor_property('blend_type'), L.get_editor_property('preview_weight'))
    if isinstance(e, unreal.MaterialExpressionConstant):
        line += ' R=%s' % e.get_editor_property('r')
    print(line)
    print('    inputs:', feeds(e))
    try: print('    input names:', MEL.get_material_expression_input_names(e))
    except Exception as ex: pass
