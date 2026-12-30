import unreal, os
for p in ['/Game/Cevre/Dag/Tunel/SM_Tunel_Tup_6m/StaticMeshes/SM_Tunel_Tup_6m', '/Game/Cevre/Dag/Tunel/SM_Tunel_Agzi/StaticMeshes/SM_Tunel_Agzi',
          '/Game/Cevre/Dag/Tunel/SM_IstinatDuvari_Tas_6m/StaticMeshes/SM_IstinatDuvari_Tas_6m', '/Game/Cevre/Dag/Tunel/SM_Tunel_Lambasi/StaticMeshes/SM_Tunel_Lambasi']:
    fn = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()) + p[len('/Game/'):] + '.uasset'
    print(p, os.path.exists(fn), fn)
dirty = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
print('DIRTY', [d.get_name() for d in dirty])
