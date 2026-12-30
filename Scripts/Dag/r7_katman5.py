import unreal
MEL = unreal.MaterialEditingLibrary
mf = unreal.load_asset('/Game/Cevre/Dag/Yuzeyler/MF_Yuzey_GravelOnSoil')
t = unreal.AssetExportTask(); t.object = mf; t.filename = r'C:\Users\TR\AppData\Local\Temp\claude\mf_gravel.t3d'; t.automated = True; t.prompt = False
unreal.Exporter.run_asset_export_task(t)
P = '/Game/Materials/M_IstasyonZemini'
m = unreal.load_asset(P)
def src_of(e):
    return {n: (s, MEL.get_input_node_output_name_for_material_expression(e, s)) for n, s in zip(MEL.get_material_expression_input_names(e), MEL.get_inputs_for_material_expression(m, e)) if s}
def snap():
    out = {}
    for e in MEL.get_material_expressions(m):
        out[e.get_name()] = {n: (s.get_name(), o) for n, (s, o) in src_of(e).items()}
    return out
blends = {}
fcs = []
for e in MEL.get_material_expressions(m):
    if isinstance(e, unreal.MaterialExpressionLandscapeLayerBlend):
        blends[src_of(e)['Layer Yamac'][1]] = e
    if isinstance(e, unreal.MaterialExpressionMaterialFunctionCall):
        fcs.append((e.get_editor_property('material_expression_editor_x'), e.get_editor_property('material_expression_editor_y'), e.get_name(), e.get_editor_property('material_function').get_name()))
assert set(blends) == {'BaseColor', 'Roughness', 'Normal'}
for f in sorted(fcs, key=lambda x: (x[0], x[1])): print('FC', f)
snap_before = snap()
NEW = [('Boulder','MF_Yuzey_Boulder01'),('RockMoss','MF_Yuzey_RockMoss'),('GrassMedium','MF_Yuzey_GrassMedium'),('GravelOnSoil','MF_Yuzey_GravelOnSoil'),('Snow','MF_Yuzey_Snow')]
existing = [str(l.get_editor_property('layer_name')) for l in blends['BaseColor'].get_editor_property('layers')]
print('EXISTING', existing)
NEW = [x for x in NEW if x[0] not in existing]
col = [f for f in fcs if f[0] == -1488] or fcs
x0 = col[0][0]; ymax = max(f[1] for f in col)
bx = None
for e in MEL.get_material_expressions(m):
    if isinstance(e, unreal.MaterialExpressionBreakMaterialAttributes): bx = e.get_editor_property('material_expression_editor_x')
bmas = {}
for i, (ln, mfn) in enumerate(NEW):
    y = ymax + 320 * (i + 1)
    fc = MEL.create_material_expression(m, unreal.MaterialExpressionMaterialFunctionCall, x0, y)
    fc.set_editor_property('material_function', unreal.load_asset('/Game/Cevre/Dag/Yuzeyler/' + mfn))
    br = MEL.create_material_expression(m, unreal.MaterialExpressionBreakMaterialAttributes, bx if bx is not None else x0 + 320, y)
    print('MF', ln, fc.get_name(), br.get_name(), (x0, y), MEL.connect_material_expressions(fc, 'Yuzey', br, 'Attr'))
    bmas[ln] = br
for prop, b in blends.items():
    before = src_of(b)
    layers = list(b.get_editor_property('layers'))
    for ln, _ in NEW:
        L = unreal.LayerBlendInput()
        L.set_editor_property('layer_name', ln)
        L.set_editor_property('blend_type', unreal.LandscapeLayerBlendType.LB_WEIGHT_BLEND)
        L.set_editor_property('preview_weight', 0.0)
        layers.append(L)
    b.set_editor_property('layers', layers)
    now = src_of(b)
    for pin, (s, out) in before.items():
        if pin not in now: print('RECONNECT', prop, pin, MEL.connect_material_expressions(s, out, b, pin))
    for ln, _ in NEW:
        print('CONN', prop, ln, MEL.connect_material_expressions(bmas[ln], prop, b, 'Layer ' + ln))
    print('LAYERS', prop, [(str(l.get_editor_property('layer_name')), str(l.get_editor_property('blend_type')).split('.')[-1][:16], l.get_editor_property('preview_weight')) for l in b.get_editor_property('layers')])
MEL.recompile_material(m)
print('SAVE', unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
after = snap()
diff = [(k, before_v, after.get(k)) for k, before_v in snap_before.items() if after.get(k) != before_v]
for k, b_, a_ in diff:
    extra = {p: v for p, v in (a_ or {}).items() if p not in b_}
    lost = {p: v for p, v in b_.items() if (a_ or {}).get(p) != v}
    print('CHANGED', k, 'lost/changed:', lost, 'added:', extra)
print('NODES before/after', len(snap_before), len(after))
print('STATS', MEL.get_statistics(m))
