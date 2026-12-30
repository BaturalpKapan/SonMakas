import unreal, json
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cd = json.load(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/v/v7_arg.json'))['cd']
for a in sub.get_all_level_actors():
    if a.get_actor_label() == 'TMP_Yuzey_Isik': sub.destroy_actor(a)
li = sub.spawn_actor_from_class(unreal.PointLight, unreal.Vector(-2500, -800, 40000 + 2200), unreal.Rotator(0, 0, 0))
li.set_actor_label('TMP_Yuzey_Isik'); lc = li.point_light_component
lc.set_mobility(unreal.ComponentMobility.MOVABLE); lc.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
lc.set_intensity(cd); lc.set_attenuation_radius(8000.0); lc.set_cast_shadows(False)
print('ISIK', cd)
