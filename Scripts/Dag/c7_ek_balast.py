import unreal
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = sub.get_all_level_actors()
print('EXISTING', [a.get_actor_label() for a in acts if 'Balast_Ek' in a.get_actor_label()])
mat = unreal.load_asset('/Game/Cevre/Dag/Tunel/SM_Tunel_Agzi/Materials/Balast')
print('MAT', type(mat).__name__, mat.get_path_name())
cube = unreal.load_asset('/Engine/BasicShapes/Cube')
p = [a for a in acts if a.get_actor_label() == 'DAG_Tunel_Agzi_Guney'][0]
T = p.get_actor_transform(); Z = p.get_actor_location().z; yaw = p.get_actor_rotation().yaw
n = 0
for (x0, x1, y0, y1) in [(140, 270, 360, 460), (140, 270, -460, -360)]:
    n += 1
    c = T.transform_location(unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, 0))
    a = sub.spawn_actor_from_object(cube, unreal.Vector(c.x, c.y, Z - 21), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, 0.4))
    a.set_actor_label('DAG_Tunel_Balast_Ek_%02d' % n)
    a.set_folder_path('Dag/02_Tunel')
    smc = a.static_mesh_component
    smc.set_material(0, mat)
    smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    smc.set_editor_property('cast_shadow', False)
    o, e = a.get_actor_bounds(False)
    print('ADDED', a.get_actor_label(), a.get_actor_location(), 'top z', o.z + e.z, 'local x %d..%d y %d..%d' % (x0, x1, y0, y1))
