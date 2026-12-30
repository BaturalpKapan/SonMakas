import unreal
m = unreal.load_asset('/Game/Cevre/Dag/Tunel/SM_Tunel_Lambasi/StaticMeshes/SM_Tunel_Lambasi')
b = m.get_bounding_box(); print('LAMBA_BOUNDS', b.min, b.max)
for i, sm in enumerate(m.static_materials):
    print('SLOT', i, sm.material_slot_name, sm.material_interface.get_path_name() if sm.material_interface else None)
mat = unreal.load_asset('/Game/Cevre/Dag/Tunel/SM_Tunel_Lambasi/Materials/Fener')
print('FENER', mat.get_class().get_name())
if isinstance(mat, unreal.MaterialInstance):
    print('PARENT', mat.parent.get_path_name() if mat.parent else None)
    for p in mat.scalar_parameter_values: print(' S', p.parameter_info.name, p.parameter_value)
    for p in mat.vector_parameter_values: print(' V', p.parameter_info.name, p.parameter_value)
    for p in mat.texture_parameter_values: print(' T', p.parameter_info.name, p.parameter_value)
# compare to an existing emissive? list another material's params for reference
ref = unreal.load_asset('/Game/Cevre/Dag/Tunel/SM_Tunel_Agzi/Materials/Trim')
if isinstance(ref, unreal.MaterialInstance):
    print('REFPARENT', ref.parent.get_path_name())
