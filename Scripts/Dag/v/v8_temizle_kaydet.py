import unreal
EAL = unreal.EditorAssetLibrary
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sub.get_all_level_actors():
    if a.get_actor_label().startswith('TMP_Yuzey'): sub.destroy_actor(a)
print('TMP_KALAN', [a.get_actor_label() for a in sub.get_all_level_actors() if a.get_actor_label().startswith('TMP_')])
print('DEL_TMP_DIR', EAL.delete_directory('/Game/Cevre/Dag/Yuzeyler/_tmp'))
dc = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
print('DIRTY', [d.get_name() for d in dc])
sv = [d for d in dc if 'LS_MakasAgirCekim' not in d.get_name()]
if sv: print('SAVE_CONTENT', unreal.EditorLoadingAndSavingUtils.save_packages(sv, True))
print('SAVE_MAP', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
print('STILL_DIRTY', [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()], [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
print('YUZEYLER', EAL.list_assets('/Game/Cevre/Dag/Yuzeyler', recursive=True))
