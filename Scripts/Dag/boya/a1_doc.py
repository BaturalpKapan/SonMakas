import unreal
for n in ['render_weightmap','render_weightmaps','landscape_import_weightmap_from_render_target','get_target_layer_names','landscape_export_heightmap_to_render_target']:
    print('==', n); print(getattr(unreal.Landscape, n).__doc__)
print([n for n in dir(unreal.LandscapeEditorSubsystem)] if hasattr(unreal,'LandscapeEditorSubsystem') else 'no LES')
print([n for n in dir(unreal) if 'Landscape' in n])
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print('dirty', w.get_package().is_dirty() if hasattr(w.get_package(),'is_dirty') else '?')
print(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() if hasattr(unreal.EditorLoadingAndSavingUtils,'get_dirty_map_packages') else '')
