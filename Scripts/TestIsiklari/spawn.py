import unreal
cls = unreal.load_class(None, '/Script/SonMakas.TrackSwitchQTEComponent')
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = sub.get_all_level_actors()
existing = {a.get_actor_label() for a in actors}
for a in sorted(actors, key=lambda x: x.get_actor_label()):
    if not a.get_components_by_class(cls): continue
    name = a.get_actor_label()
    label = 'TEST_Isik_' + name
    if label in existing:
        print('SKIP exists', label); continue
    s = a.get_components_by_class(unreal.SplineComponent)[0]
    p = s.get_location_at_spline_point(0, unreal.SplineCoordinateSpace.WORLD)
    d = s.get_direction_at_spline_point(0, unreal.SplineCoordinateSpace.WORLD)
    f = unreal.Vector(d.x, d.y, 0.0); f = f.normal()
    rot = unreal.MathLibrary.make_rot_from_x(f)
    r = unreal.MathLibrary.get_right_vector(rot)
    loc = unreal.Vector(p.x + f.x*1500 + r.x*700, p.y + f.y*1500 + r.y*700, p.z + 400)
    L = sub.spawn_actor_from_class(unreal.PointLight, loc, unreal.Rotator(0,0,0))
    L.set_actor_label(label)
    L.set_folder_path('TestIsiklari')
    c = L.point_light_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property('intensity_units', unreal.LightUnits.UNITLESS)
    c.set_intensity(8000.0)
    c.set_attenuation_radius(2500.0)
    c.set_light_color(unreal.LinearColor(255/255., 200/255., 140/255., 1.0))  # sRGB-ish via FColor below
    c.set_editor_property('light_color', unreal.Color(r=255, g=200, b=140, a=255))
    c.set_cast_shadows(False)
    print('LIGHT', label, 'fwd', f, 'right', r, 'loc', L.get_actor_location(), 'units', c.get_editor_property('intensity_units'), 'int', c.get_editor_property('intensity'))
