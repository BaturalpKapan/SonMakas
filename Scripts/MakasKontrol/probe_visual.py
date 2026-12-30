"""READ-ONLY: every actor whose label/class/mesh mentions makas/kol/raybus/station/start/spawn, with nearest rail spline."""
import unreal as u, json, pathlib
W = pathlib.Path(r'C:\Users\TR\Desktop\UnrealProjects\SonMakas\Scripts\MakasKontrol')
eas = u.get_editor_subsystem(u.EditorActorSubsystem); actors = eas.get_all_level_actors()
V = lambda v: [round(v.x, 1), round(v.y, 1), round(v.z, 1)]
splines = [(a, s) for a in actors for s in a.get_components_by_class(u.SplineComponent)]
def near(p, skip=None):
    r = []
    for a, s in splines:
        if a == skip: continue
        q = s.find_location_closest_to_world_location(p, u.SplineCoordinateSpace.WORLD)
        k = s.find_input_key_closest_to_world_location(p)
        t = s.get_direction_at_spline_input_key(k, u.SplineCoordinateSpace.WORLD)
        r.append((round((q - p).length(), 1), a.get_actor_label() + '.' + s.get_name(), V(q), V(t * 100)))
    return sorted(r)[:3]
KEYS = ('makas', 'kol', 'raybus', 'kumanda', 'sinyal', 'signal', 'playerstart', 'istasyon', 'station', 'train', 'tren', 'sefer', 'spawn')
out = []
for a in actors:
    meshes = []
    for c in a.get_components_by_class(u.StaticMeshComponent):
        m = c.get_editor_property('static_mesh')
        if m:
            o_, e_, r_ = u.SystemLibrary.get_component_bounds(c)
            meshes.append({'comp': c.get_name(), 'mesh': m.get_path_name(), 'world': V(c.get_world_location()), 'yaw': round(c.get_world_rotation().yaw, 1), 'bounds_center': V(o_), 'bounds_ext': V(e_)})
    blob = (a.get_actor_label() + a.get_class().get_name() + ' '.join(m['mesh'] for m in meshes)).lower()
    if not any(k in blob for k in KEYS): continue
    if 'halka_' in a.get_actor_label().lower() and a.get_class().get_name() == 'StaticMeshActor': continue
    out.append({'label': a.get_actor_label(), 'class': a.get_class().get_name(), 'loc': V(a.get_actor_location()), 'yaw': round(a.get_actor_rotation().yaw, 1),
                'scale': V(a.get_actor_scale3d()), 'folder': str(a.get_folder_path()), 'meshes': meshes[:6], 'nearest_rail': near(a.get_actor_location(), a)})
(W / 'probe_visual.json').write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')
print('MK_VIS_OK', len(out))
