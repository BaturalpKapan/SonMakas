import unreal as u
if u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor(): raise SystemExit('PIE acik')
w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
print('SAVE MAP', u.EditorLoadingAndSavingUtils.save_map(w, '/Game/Maps/TrainStatiton_Halka'))
dirty = [p.get_name() for p in u.EditorLoadingAndSavingUtils.get_dirty_content_packages()] if hasattr(u.EditorLoadingAndSavingUtils, 'get_dirty_content_packages') else '?'
print('STILL DIRTY content', dirty)
print('LGT dirty?', u.EditorAssetLibrary.load_asset('/Game/Cevre/Cim/LGT_GrassMedium').get_package().is_dirty() if hasattr(u.Package, 'is_dirty') else '?')
