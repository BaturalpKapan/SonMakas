import unreal
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = sub.get_all_level_actors()
p = [a for a in acts if a.get_actor_label() == 'DAG_Tunel_Agzi_Guney'][0]
T = p.get_actor_transform(); Z = p.get_actor_location().z
for lab, (x0, x1, y0, y1) in [('DAG_Tunel_Balast_Ek_01', (120, 280, 350, 560)), ('DAG_Tunel_Balast_Ek_02', (120, 280, -560, -350))]:
    a = [q for q in acts if q.get_actor_label() == lab][0]
    c = T.transform_location(unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, 0))
    a.set_actor_location(unreal.Vector(c.x, c.y, Z - 21), False, False)
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, 0.4))
    o, e = a.get_actor_bounds(False)
    print(lab, a.get_actor_location(), a.get_actor_scale3d(), 'top', o.z + e.z)
