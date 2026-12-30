import unreal
EAL = unreal.EditorAssetLibrary
for s in ['DampSand','ForestFloor','GrayRocks','Mountainside','RockFace','RockyTrail']:
    for a in EAL.list_assets('/Game/Cevre/'+s, recursive=True, include_folder=False):
        r = EAL.find_package_referencers_for_asset(a.split('.')[0], False)
        if r: print('REF', a.split('.')[0].split('/')[-1], list(r))
print('MFCLS', hasattr(unreal.MaterialExpressionMaterialFunctionCall, 'set_material_function'), [m for m in dir(unreal.MaterialEditingLibrary) if 'function' in m.lower() or 'stat' in m.lower() or 'compile' in m.lower()])
print([p for p in dir(unreal.MaterialExpressionFunctionInput) if not p.startswith('_')][:80])
print(list(unreal.SamplerSourceMode.__members__.keys()) if hasattr(unreal.SamplerSourceMode,'__members__') else dir(unreal.SamplerSourceMode))
