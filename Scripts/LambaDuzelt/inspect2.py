import unreal as u, math
acts = u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
tr=[a for a in acts if 'Raybus' in a.get_class().get_name()][0]
print('TRAIN', tr.get_actor_location(), tr.get_actor_rotation(), 'fwd', tr.get_actor_forward_vector())
for c in tr.get_components_by_class(u.SceneComponent):
    print('  ', c.get_name(), c.get_class().get_name(), [str(t) for t in c.component_tags], 'rel', c.relative_location, 'world', c.get_world_location())
o,e = tr.get_actor_bounds(False); print('  bounds', o, e)
lamps=[a for a in acts if isinstance(a,u.StationSignal)]
for L in lamps:
    p=L.get_actor_location()
    print('=== LAMP', L.get_actor_label(), p)
    o,e=L.get_actor_bounds(False); print('  lamp bounds', o, e)
    sm=[c for c in L.get_components_by_class(u.StaticMeshComponent) if 'StationSignal' in [str(t) for t in c.component_tags]][0]
    b=sm.static_mesh.get_bounding_box(); print('  mesh local bbox', b.min, b.max)
    near=[]
    for a in acts:
        if a==L or isinstance(a,u.StationSignal): continue
        q=a.get_actor_location(); d=math.hypot(q.x-p.x,q.y-p.y)
        if d<3000:
            o,e=a.get_actor_bounds(False)
            near.append((d,a.get_actor_label(),a.get_class().get_name(),q,a.get_actor_rotation().yaw,o,e))
    for n in sorted(near,key=lambda x:x[0])[:25]:
        print('   %.0f %s [%s] loc(%.0f,%.0f,%.0f) yaw %.1f bc(%.0f,%.0f) ext(%.0f,%.0f,%.0f)'%(n[0],n[1],n[2],n[3].x,n[3].y,n[3].z,n[4],n[5].x,n[5].y,n[6].x,n[6].y,n[6].z))
