import unreal as u
acts=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
tr=[a for a in acts if 'Raybus' in a.get_class().get_name()][0]
b=tr.get_component_by_class(u.BoxComponent); c=tr.get_component_by_class(u.CapsuleComponent)
print('box rel',b.relative_location,'ext',b.box_extent,'scale',b.relative_scale3d)
print('caps rel',c.relative_location,'r',c.capsule_radius,'hh',c.capsule_half_height,'scale',c.relative_scale3d)
for a in acts:
    if isinstance(a,u.StationSignal):
        s=a.get_component_by_class(u.SphereComponent); print(a.get_actor_label(),'sphere r',s.sphere_radius,'world',s.get_world_location(),'scaled',s.get_scaled_sphere_radius())
