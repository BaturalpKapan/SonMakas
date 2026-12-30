import unreal
for p in ['/Game/Cevre/Dag/Tunel/SM_Tunel_Agzi/StaticMeshes/SM_Tunel_Agzi', '/Game/Cevre/Dag/Tunel/SM_Tunel_Tup_6m/StaticMeshes/SM_Tunel_Tup_6m', '/Game/Cevre/Dag/Tunel/SM_Tunel_Lambasi/StaticMeshes/SM_Tunel_Lambasi']:
    m = unreal.load_asset(p); b = m.get_bounding_box(); print('BOUNDS', p.split('/')[-1], b.min, b.max)
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
spl = [a for a in sub.get_all_level_actors() if a.get_actor_label() == 'Baglanti_R_P4'][0].get_components_by_class(unreal.SplineComponent)[0]
W = unreal.SplineCoordinateSpace.WORLD
for d in [35639, 35639+120, 39000, 43305-120, 43305]:
    print('SP', d, spl.get_location_at_distance_along_spline(d, W), spl.get_tangent_at_distance_along_spline(d, W).rotation().yaw if hasattr(unreal.Vector,'rotation') else spl.get_rotation_at_distance_along_spline(d, W).yaw)
for a in sub.get_all_level_actors():
    if a.get_actor_label().startswith('SM_Tunel_Agzi'):
        k = spl.find_input_key_closest_to_world_location(a.get_actor_location())
        print('PD', a.get_actor_label(), spl.get_distance_along_spline_at_spline_input_key(k))
