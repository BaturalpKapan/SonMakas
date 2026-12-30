import unreal
MEL = unreal.MaterialEditingLibrary
mf = unreal.load_asset('/Game/Cevre/Dag/Yuzeyler/MF_Yuzey_DampSand')
ex = {e.get_name(): e for e in MEL.get_material_function_expressions(mf)}
for k in ['MaterialExpressionMultiply_1','MaterialExpressionMultiply_0']:
    for p in ['a','b','const_a','const_b']:
        try: print(k, p, ex[k].get_editor_property(p))
        except Exception as e: print(k, p, 'ERR', str(e)[:80])
t = unreal.AssetExportTask(); t.object = mf; t.filename = r'C:\Users\TR\AppData\Local\Temp\claude\mf_dampsand.t3d'; t.automated = True; t.prompt = False; t.exporter = None
print('EXP', unreal.Exporter.run_asset_export_task(t), list(t.errors) if hasattr(t,'errors') else '')
