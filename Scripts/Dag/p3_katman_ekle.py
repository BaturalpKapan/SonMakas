import unreal
MEL = unreal.MaterialEditingLibrary
P = '/Game/Materials/M_IstasyonZemini'
m = unreal.load_asset(P)
ex = {e.get_name(): e for e in MEL.get_material_expressions(m)}
def src_of(e):
    return {n: (s, MEL.get_input_node_output_name_for_material_expression(e, s)) for n, s in zip(MEL.get_material_expression_input_names(e), MEL.get_inputs_for_material_expression(m, e)) if s}
# identify blends by which BMA output feeds them
blends = {}
for e in ex.values():
    if isinstance(e, unreal.MaterialExpressionLandscapeLayerBlend):
        s = src_of(e)
        blends[s['Layer Yamac'][1]] = e
print('BLENDS', {k: v.get_name() for k, v in blends.items()})
assert set(blends) == {'BaseColor', 'Roughness', 'Normal'}
before = {k: src_of(v) for k, v in blends.items()}
NEW = [('DampSand','MF_Yuzey_DampSand'),('ForestFloor','MF_Yuzey_ForestFloor'),('GrayRocks','MF_Yuzey_GrayRocks'),('RockyTrail','MF_Yuzey_RockyTrail')]
existing = [str(l.get_editor_property('layer_name')) for l in blends['BaseColor'].get_editor_property('layers')]
NEW = [x for x in NEW if x[0] not in existing]
bmas = {}
for i, (ln, mfn) in enumerate(NEW):
    y = 360 + i * 320
    fc = MEL.create_material_expression(m, unreal.MaterialExpressionMaterialFunctionCall, -1488, y)
    fc.set_editor_property('material_function', unreal.load_asset('/Game/Cevre/Dag/Yuzeyler/' + mfn))
    MEL.update_material_function(fc.get_editor_property('material_function'), m) if False else None
    br = MEL.create_material_expression(m, unreal.MaterialExpressionBreakMaterialAttributes, -1168, y)
    ok = MEL.connect_material_expressions(fc, 'Yuzey', br, 'Attr')
    print('MF', ln, fc.get_name(), br.get_name(), ok)
    bmas[ln] = br
for prop, b in blends.items():
    layers = list(b.get_editor_property('layers'))
    for ln, _ in NEW:
        L = unreal.LayerBlendInput()
        L.set_editor_property('layer_name', ln)
        L.set_editor_property('blend_type', unreal.LandscapeLayerBlendType.LB_WEIGHT_BLEND)
        L.set_editor_property('preview_weight', 0.0)
        layers.append(L)
    b.set_editor_property('layers', layers)
    names = MEL.get_material_expression_input_names(b)
    print('PINS', prop, names)
    # re-check old wiring; reconnect if lost
    now = src_of(b)
    for pin, (s, out) in before[prop].items():
        if pin not in now:
            print('RECONNECT', prop, pin, MEL.connect_material_expressions(s, out, b, pin))
    for ln, _ in NEW:
        print('CONN', prop, ln, MEL.connect_material_expressions(bmas[ln], prop, b, 'Layer ' + ln))
MEL.recompile_material(m)
print('SAVE', unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
for e in MEL.get_material_expressions(m):
    for n, (s, o) in src_of(e).items(): print('W', e.get_name(), n, '<-', s.get_name(), o)
print('STATS', MEL.get_statistics(m))
