import unreal
exec(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/f_ortak.py').read())
for lab, L in LS.items():
    print(lab, [(x.get_name_bp(), x.get_editor_property('visible')) for x in L.get_edit_layers_bp()], 'lod_group_key', L.get_editor_property('lod_group_key'), 'forced', sorted(set(c.get_editor_property('forced_lod') for c in L.get_components_by_class(unreal.LandscapeComponent))),
          'lod0ss', L.get_editor_property('lod0_screen_size'), 'lod0dist', L.get_editor_property('lod0_distribution_setting'), 'loddist', L.get_editor_property('lod_distribution_setting'))
print('DIRTY_BEFORE', [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()], [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
print('SAVE_MAP', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
print('DIRTY_AFTER', [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()], [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
