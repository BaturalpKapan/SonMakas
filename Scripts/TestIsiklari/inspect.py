import unreal
cls = unreal.load_class(None, '/Script/SonMakas.TrackSwitchQTEComponent')
print('CLS', cls)
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sub.get_all_level_actors():
    comps = a.get_components_by_class(cls) if cls else []
    if not comps: continue
    splines = a.get_components_by_class(unreal.SplineComponent)
    print('SW', a.get_actor_label(), a.get_name(), a.get_actor_location(), 'nspl', len(splines))
    for s in splines:
        p = s.get_location_at_spline_point(0, unreal.SplineCoordinateSpace.WORLD)
        d = s.get_direction_at_spline_point(0, unreal.SplineCoordinateSpace.WORLD)
        print('   SPL', s.get_name(), 'pts', s.get_number_of_spline_points(), p, d)
