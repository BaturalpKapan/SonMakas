import unreal, shutil, time, os
dirty = [d for d in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages() if d.get_name().startswith('/Game/Cevre/Dag/')]
print('SAVE_DAG', unreal.EditorLoadingAndSavingUtils.save_packages(dirty, True), [d.get_name() for d in dirty])
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print('SAVED_MAP', les.save_current_level())
proj = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
ts = time.strftime('%Y%m%d_%H%M%S')
dd = os.path.join(proj, 'Saved', 'DagYedek')
src = os.path.join(proj, 'Content', 'Maps', 'TrainStatiton_Halka.umap')
dst = os.path.join(dd, 'TrainStatiton_Halka_%s_onluk_once.umap' % ts)
shutil.copy2(src, dst); print('BACKUP', dst, os.path.getsize(dst))
s = os.path.join(proj, 'Content', 'Cevre', 'Dag', 'Tunel', 'SM_Tunel_Agzi')
d = os.path.join(dd, 'SM_Tunel_Agzi_%s_onluk_once' % ts)
shutil.copytree(s, d); print('BACKUP_DIR', d)
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def snap():
    return {a.get_actor_label(): (a.get_actor_location(), a.get_actor_rotation()) for a in sub.get_all_level_actors() if a.get_actor_label().startswith('DAG_Tunel_')}
before = snap()
t = unreal.AssetImportTask()
t.filename = os.path.join(proj, 'Assetler', 'Dag', 'Tunel', 'SM_Tunel_Agzi.glb')
t.destination_path = '/Game/Cevre/Dag/Tunel'
t.automated = True; t.save = False; t.replace_existing = True
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
print('IMPORTED', list(t.imported_object_paths))
m = unreal.load_asset('/Game/Cevre/Dag/Tunel/SM_Tunel_Agzi/StaticMeshes/SM_Tunel_Agzi')
b = m.get_bounding_box(); print('BOUNDS', b.min, b.max)
for i, sm in enumerate(m.static_materials):
    print('  SLOT', i, sm.material_slot_name, sm.material_interface.get_path_name() if sm.material_interface else None)
after = snap()
for k, v in before.items():
    w = after.get(k)
    if w is None or (v[0]-w[0]).length() > 0.01: print('MOVED', k)
dirty = [d for d in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages() if d.get_name().startswith('/Game/Cevre/Dag/')]
print('SAVE_DAG2', unreal.EditorLoadingAndSavingUtils.save_packages(dirty, True), [d.get_name() for d in dirty])
print('NEW_ASSETS', [a for a in unreal.EditorAssetLibrary.list_assets('/Game/Cevre/Dag/Tunel/SM_Tunel_Agzi', recursive=True)])
