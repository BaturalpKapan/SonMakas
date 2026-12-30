import unreal, shutil, os, time
dirty = [d for d in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages() if d.get_name().startswith('/Game/Cevre/Dag/')]
print('SAVE', unreal.EditorLoadingAndSavingUtils.save_packages(dirty, True), len(dirty))
proj = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
dd = os.path.join(proj, 'Saved', 'DagYedek')
ts = '20261201_182403'
for n in ['SM_Tunel_Tup_6m', 'SM_Tunel_Agzi']:
    s = os.path.join(proj, 'Content', 'Cevre', 'Dag', 'Tunel', n)
    d = os.path.join(dd, '%s_%s_taban_once' % (n, ts))
    shutil.copytree(s, d); print('BACKUP_DIR', d)
    for r, _, fs in os.walk(d):
        for f in fs: print('  ', os.path.relpath(os.path.join(r, f), d))
