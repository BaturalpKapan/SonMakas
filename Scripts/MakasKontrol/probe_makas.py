"""READ-ONLY: dump BP_Makas01_YanHat instances vs rail splines / meshes in the current level."""
import unreal as u, json, pathlib
W = pathlib.Path(r'C:\Users\TR\Desktop\UnrealProjects\SonMakas\Scripts\MakasKontrol')
eas = u.get_editor_subsystem(u.EditorActorSubsystem)
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
actors = eas.get_all_level_actors()
V = lambda v: [round(v.x, 1), round(v.y, 1), round(v.z, 1)]
out = {'map': world.get_path_name(), 'makas': [], 'trains': [], 'splines': [], 'nearby_meshes': {}}
splines = []
for a in actors:
    for s in a.get_components_by_class(u.SplineComponent):
        splines.append((a, s))
        n = s.get_number_of_spline_points()
        out['splines'].append({'actor': a.get_actor_label(), 'class': a.get_class().get_name(), 'comp': s.get_name(), 'points': n,
                               'p0': V(s.get_location_at_spline_point(0, u.SplineCoordinateSpace.WORLD)),
                               'dir0': V(s.get_direction_at_spline_point(0, u.SplineCoordinateSpace.WORLD) * 100),
                               'pN': V(s.get_location_at_spline_point(n - 1, u.SplineCoordinateSpace.WORLD)), 'length': round(s.get_spline_length())})
    cn = a.get_class().get_name()
    if 'Train' in cn and 'Station' not in cn and 'Board' not in cn:
        out['trains'].append({'label': a.get_actor_label(), 'class': cn, 'loc': V(a.get_actor_location()), 'fwd': V(a.get_actor_forward_vector() * 100)})

def nearest_on_splines(p, skip_actor=None):
    best = []
    for a, s in splines:
        if a == skip_actor: continue
        q = s.find_location_closest_to_world_location(p, u.SplineCoordinateSpace.WORLD)
        best.append((round((q - p).length(), 1), a.get_actor_label() + '.' + s.get_name(), V(q)))
    best.sort(key=lambda b: b[0]); return best[:4]

for a in actors:
    if not a.get_class().get_name().startswith('BP_Makas01_YanHat'): continue
    d = {'label': a.get_actor_label(), 'name': a.get_name(), 'loc': V(a.get_actor_location()), 'rot': str(a.get_actor_rotation()), 'scale': V(a.get_actor_scale3d()), 'comps': []}
    for c in a.get_components_by_class(u.SceneComponent):
        e = {'name': c.get_name(), 'class': c.get_class().get_name(), 'world': V(c.get_world_location()), 'rel': V(c.get_editor_property('relative_location')),
             'attach': c.get_attach_parent().get_name() if c.get_attach_parent() else None, 'visible': c.is_visible()}
        if isinstance(c, u.StaticMeshComponent):
            m = c.get_editor_property('static_mesh'); e['mesh'] = m.get_path_name() if m else None
            o, ext = c.get_local_bounds(); e['bounds_world_center'] = V(c.bounds.origin) if hasattr(c, 'bounds') else None
            e['nearest_other_splines'] = nearest_on_splines(c.get_world_location(), a)
        if isinstance(c, u.BoxComponent):
            e['extent'] = V(c.get_scaled_box_extent()); e['nearest_other_splines'] = nearest_on_splines(c.get_world_location(), a)
        if isinstance(c, u.SplineComponent):
            e['p0'] = V(c.get_location_at_spline_point(0, u.SplineCoordinateSpace.WORLD)); e['dir0'] = V(c.get_direction_at_spline_point(0, u.SplineCoordinateSpace.WORLD) * 100)
            e['nearest_other_splines_to_p0'] = nearest_on_splines(c.get_location_at_spline_point(0, u.SplineCoordinateSpace.WORLD), a)
        d['comps'].append(e)
    # nearby static mesh actors (rail pieces) around actor
    near = []
    for b in actors:
        if b == a or not isinstance(b, u.StaticMeshActor): continue
        dist = (b.get_actor_location() - a.get_actor_location()).length()
        if dist < 3000:
            m = b.static_mesh_component.get_editor_property('static_mesh')
            near.append((round(dist), b.get_actor_label(), m.get_name() if m else None, V(b.get_actor_location()), str(b.get_actor_rotation())))
    near.sort(); d['near_static_meshes'] = near[:15]
    out['makas'].append(d)
(W / 'probe_makas.json').write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')
print('MK_PROBE_OK', len(out['makas']), len(splines))
