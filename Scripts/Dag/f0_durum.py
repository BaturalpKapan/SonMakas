import unreal
# READ-ONLY: dirty packages, current level, extents
print('DIRTY_CONTENT', [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
print('DIRTY_MAP', [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print('WORLD', world.get_path_name())
acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
for lab in ['Landscape3', 'Ag_Zemin_2_-1']:
    L = [a for a in acts if a.get_actor_label() == lab][0]
    o, e = L.get_actor_bounds(False)
    print(lab, 'bounds min', o - e, 'max', o + e, 'comps', len(L.get_components_by_class(unreal.LandscapeComponent)))
    print('  vis', [(x.get_name_bp(), x.get_editor_property('visible'), x.get_editor_property('locked')) for x in L.get_edit_layers_bp()])
print('DONE')
