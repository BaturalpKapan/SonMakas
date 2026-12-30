import unreal, shutil, time, os
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print('SAVED', les.save_current_level())
proj = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
ts = time.strftime('%Y%m%d_%H%M%S')
dd = os.path.join(proj, 'Saved', 'DagYedek')
src = os.path.join(proj, 'Content', 'Maps', 'TrainStatiton_Halka.umap')
dst = os.path.join(dd, 'TrainStatiton_Halka_%s_taban_once.umap' % ts)
shutil.copy2(src, dst); print('BACKUP', dst, os.path.getsize(dst))
for n in ['SM_Tunel_Tup_6m', 'SM_Tunel_Agzi']:
    s = os.path.join(proj, 'Content', 'Cevre', 'Dag', 'Tunel', n)
    d = os.path.join(dd, '%s_%s_taban_once' % (n, ts))
    shutil.copytree(s, d); print('BACKUP_DIR', d)
    for r, _, fs in os.walk(s):
        for f in fs: print('  ', os.path.relpath(os.path.join(r, f), s))
    m = unreal.load_asset('/Game/Cevre/Dag/Tunel/%s/StaticMeshes/%s' % (n, n))
    b = m.get_bounding_box(); print('BOUNDS', n, b.min, b.max)
    for i, sm in enumerate(m.static_materials):
        print('  SLOT', i, sm.material_slot_name, sm.material_interface.get_path_name() if sm.material_interface else None)
    ad = m.get_editor_property('asset_import_data')
    print('  IMPORTDATA', type(ad).__name__, ad.get_first_filename() if ad else None)
