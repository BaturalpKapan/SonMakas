import unreal as u, json, pathlib
W = pathlib.Path(r'C:\Users\TR\Desktop\UnrealProjects\SonMakas\Scripts\MakasKontrol')
eas = u.get_editor_subsystem(u.EditorActorSubsystem); actors = eas.get_all_level_actors()
V = lambda v: [round(v.x, 1), round(v.y, 1), round(v.z, 1)]
C = u.Vector(-19000, -6000, 0)
out = []
for a in actors:
    for c in a.get_components_by_class(u.PrimitiveComponent):
        if isinstance(c, (u.SplineComponent,)) : continue
        o, e, r = u.SystemLibrary.get_component_bounds(c)
        # overlap of bounds with a 8000x14000 region around M01
        if abs(o.x - C.x) - e.x < 4000 and abs(o.y - C.y) - e.y < 7000 and e.length() < 20000 and e.length() > 1:
            m = c.get_editor_property('static_mesh') if isinstance(c, u.StaticMeshComponent) else None
            out.append({'actor': a.get_actor_label(), 'class': a.get_class().get_name(), 'comp': c.get_name(), 'ccls': c.get_class().get_name(), 'mesh': m.get_name() if m else None,
                        'world': V(c.get_world_location()), 'yaw': round(c.get_world_rotation().yaw, 1), 'bc': V(o), 'be': V(e), 'vis': c.is_visible()})
(W / 'near_m01.json').write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8'); print('MK_NEAR', len(out))
