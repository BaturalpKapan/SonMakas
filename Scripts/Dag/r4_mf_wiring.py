import unreal
MEL = unreal.MaterialEditingLibrary
mf = unreal.load_asset('/Game/Cevre/Dag/Yuzeyler/MF_Yuzey_DampSand')
for e in MEL.get_material_function_expressions(mf):
    names = MEL.get_material_expression_input_names(e)
    try:
        srcs = MEL.get_inputs_for_material_expression(mf, e)
    except Exception as ex:
        print('ERR', ex); break
    for n, s in zip(names, srcs):
        if s: print(e.get_name(), n, '<-', s.get_name(), MEL.get_input_node_output_name_for_material_expression(e, s))
for t in ['/Game/Cevre/Boulder01/boulder_01_diff_4k','/Game/Cevre/RockMossSet/rock_moss_set_02_diff_4k']:
    ai = unreal.load_asset(t).get_editor_property('asset_import_data')
    print(t, ai.get_first_filename() if ai else None)
mi = unreal.load_asset('/Game/Fab/Megascans/Surfaces/Gravel_on_Soil_rmrkzip0/High/rmrkzip0_tier_1/Materials/MI_rmrkzip0')
print('MI parent', mi.get_editor_property('parent').get_path_name())
print([ (str(p.parameter_info.name), p.parameter_value) for p in mi.get_editor_property('scalar_parameter_values')])
print([ (str(p.parameter_info.name)) for p in mi.get_editor_property('static_parameters').get_editor_property('static_switch_parameters')] if hasattr(mi,'static_parameters') else '')
