import unreal
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print('WORLD', world.get_path_name())
for a in sub.get_all_level_actors():
    lab = a.get_actor_label()
    mp = ''
    if isinstance(a, unreal.StaticMeshActor):
        m = a.static_mesh_component.static_mesh
        mp = m.get_path_name() if m else ''
    if '/Cevre/Dag/Tunel' in mp or 'tunel' in lab.lower() or 'DAG' in lab or 'Baglanti_R_P4' in lab or 'Istinat' in lab:
        print('ACT', lab, a.get_class().get_name(), mp, a.get_actor_location(), a.get_actor_rotation(), a.get_actor_scale3d(), a.get_folder_path())
for ad in unreal.EditorAssetLibrary.list_assets('/Game/Cevre/Dag/Tunel', recursive=True):
    print('ASSET', ad)
# spline
for a in sub.get_all_level_actors():
    if a.get_actor_label() == 'Baglanti_R_P4':
        comps = a.get_components_by_class(unreal.SplineComponent)
        for c in comps:
            n = c.get_number_of_spline_points(); L = c.get_spline_length()
            print('SPLINE', c.get_name(), n, L, a.get_actor_location(), a.get_actor_rotation())
            for i in range(n):
                print(' P', i, c.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD))
# dirty?
print('DIRTY', unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() if hasattr(unreal.EditorLoadingAndSavingUtils,'get_dirty_map_packages') else 'n/a')
