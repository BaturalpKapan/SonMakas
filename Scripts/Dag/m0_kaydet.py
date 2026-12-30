import unreal, shutil, time, os
exec(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/f_ortak.py').read())
dc = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
print('DIRTY_CONTENT', [d.get_name() for d in dc]); print('DIRTY_MAP', [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
sv = [d for d in dc if 'LS_MakasAgirCekim' not in d.get_name()]
if sv: print('SAVE_CONTENT', unreal.EditorLoadingAndSavingUtils.save_packages(sv, True))
print('SAVE_MAP', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
print('STILL_DIRTY', [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()], [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
proj = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
ts = time.strftime('%Y%m%d_%H%M%S')
dst = os.path.join(proj, 'Saved', 'DagYedek', 'TrainStatiton_Halka_%s_dikis2_once.umap' % ts)
shutil.copy2(os.path.join(proj, 'Content', 'Maps', 'TrainStatiton_Halka.umap'), dst); print('BACKUP', dst, os.path.getsize(dst))
for lab in LS:
    print(lab, [(x.get_name_bp(), x.get_editor_property('visible')) for x in LS[lab].get_edit_layers_bp()])
    export(lab, 'F2')
for lab in LS: set_vis(lab, False, True)
print('DONE')
