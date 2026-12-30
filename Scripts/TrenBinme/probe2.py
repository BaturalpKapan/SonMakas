import unreal, collections
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = eas.get_all_level_actors()
c = collections.Counter()
for a in acts:
    if isinstance(a, unreal.StaticMeshActor):
        sm=a.static_mesh_component.static_mesh; c[sm.get_name() if sm else None]+=1
print(c)
t=[a for a in acts if a.get_class().get_name()=='SM_SonMakas_Raybus_Blueprint_C'][0]
for comp in t.get_components_by_class(unreal.SceneComponent):
    print(comp.get_name(), comp.get_world_scale(), comp.get_editor_property('relative_scale3d'))
smc=t.get_components_by_class(unreal.StaticMeshComponent)[0]
o,e=smc.get_local_bounds(); b=smc.bounds if hasattr(smc,'bounds') else None
print('local',o,e)
# near-track actors around S1 platform
for a in acts:
    o,e=a.get_actor_bounds(False)
    if abs(o.x+19000)<400 and 6000<o.y<14000 and a.get_actor_label()!='SM_SonMakas_Raybus_Blueprint':
        print('NEAR', a.get_actor_label(), a.get_class().get_name(), o, e)
for a in acts:
    if a.get_class().get_name() in ('TrackSplineConnector','BP_Makas01_YanHat_C'):
        for s in a.get_components_by_class(unreal.SplineComponent):
            n=s.get_number_of_spline_points()
            print('SPL', a.get_actor_label(), s.get_name(), round(s.get_spline_length()), [ (round(p.x),round(p.y)) for p in [s.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD) for i in range(n)]])
