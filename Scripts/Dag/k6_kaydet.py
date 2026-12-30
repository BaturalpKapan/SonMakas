import unreal
acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
for lab in ['Landscape3', 'Ag_Zemin_2_-1']:
    L = [a for a in acts if a.get_actor_label() == lab][0]
    print(lab, [(x.get_name_bp(), x.get_editor_property('visible')) for x in L.get_edit_layers_bp()])
print('DIRTY_BEFORE', [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()], [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
print('SAVE_MAP', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
print('DIRTY_AFTER', [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()], [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
