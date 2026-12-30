import unreal, shutil, time, os
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ok = les.save_current_level()
print('SAVED', ok)
proj = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
src = os.path.join(proj, 'Content', 'Maps', 'TrainStatiton_Halka.umap')
dd = os.path.join(proj, 'Saved', 'DagYedek'); os.makedirs(dd, exist_ok=True)
dst = os.path.join(dd, 'TrainStatiton_Halka_%s_isik_istinat_once.umap' % time.strftime('%Y%m%d_%H%M%S'))
shutil.copy2(src, dst); print('BACKUP', dst, os.path.getsize(dst))
# bounds of existing meshes
for p in ['/Game/Cevre/Dag/Tunel/SM_Tunel_Agzi/StaticMeshes/SM_Tunel_Agzi', '/Game/Cevre/Dag/Tunel/SM_Tunel_Tup_6m/StaticMeshes/SM_Tunel_Tup_6m', '/Game/Cevre/Dag/Tunel/SM_IstinatDuvari_Tas_6m/StaticMeshes/SM_IstinatDuvari_Tas_6m']:
    m = unreal.load_asset(p); b = m.get_bounding_box(); print('BOUNDS', p.split('/')[-1], b.min, b.max)
# import lamp
lp = '/Game/Cevre/Dag/Tunel/SM_Tunel_Lambasi/StaticMeshes/SM_Tunel_Lambasi'
if not unreal.EditorAssetLibrary.does_asset_exist(lp):
    t = unreal.AssetImportTask()
    t.filename = os.path.join(proj, 'Assetler', 'Dag', 'Tunel', 'SM_Tunel_Lambasi.glb')
    t.destination_path = '/Game/Cevre/Dag/Tunel'
    t.automated = True; t.save = True; t.replace_existing = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    print('IMPORTED', list(t.imported_object_paths))
for ad in unreal.EditorAssetLibrary.list_assets('/Game/Cevre/Dag/Tunel', recursive=True):
    if 'Lamba' in ad: print('ASSET', ad)
