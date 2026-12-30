import unreal, json, math
OUT = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/TrenBinme/measure.json'
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.UnrealEditorSubsystem().get_editor_world()
acts = eas.get_all_level_actors()
res = {}
# train mesh info
train = [a for a in acts if a.get_class().get_name()=='SM_SonMakas_Raybus_Blueprint_C'][0]
smc = [c for c in train.get_components_by_class(unreal.StaticMeshComponent)][0]
sm = smc.static_mesh
res['train_mesh'] = {'path': sm.get_path_name(), 'sockets': [str(n) for n in sm.get_socket_names()] if hasattr(sm,'get_socket_names') else None,
  'num_sections': sm.get_num_sections(0), 'materials': [m.material_slot_name for m in sm.static_materials],
  }
res['train_collision_profile'] = smc.get_collision_profile_name()
def tr(a, b, complex_=True):
    hit = unreal.SystemLibrary.line_trace_single(world, a, b, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, complex_, [], unreal.DrawDebugTrace.NONE, True)
    if hit is None: return None
    h = hit.to_tuple()
    if not h[0]: return None
    loc = h[4]; act = h[9]
    return {'loc':[round(loc.x,1),round(loc.y,1),round(loc.z,1)], 'actor': act.get_actor_label() if act else None, 'comp': h[10].get_name() if h[10] else None}
# vertical traces across the gap at Y=9460 (train centre), X from -19300 to -17700
prof = []
for x in range(-19300, -17700, 25):
    prof.append({'x': x, 'hit': tr(unreal.Vector(x, 9460, 1500), unreal.Vector(x, 9460, -500))})
res['vertical_profile_y9460'] = prof
# horizontal traces from platform toward train at several heights, at several Y along train
side = []
for y in range(8700, 10300, 100):
    for z in [40, 80, 120, 160, 200, 260, 320]:
        side.append({'y': y, 'z': z, 'hit': tr(unreal.Vector(-18300, y, z), unreal.Vector(-19300, y, z))})
res['side_traces'] = side
# train floor: vertical traces inside train along its length (X=-19000)
floor = []
for y in range(8600, 10400, 50):
    floor.append({'y': y, 'from_inside_down': tr(unreal.Vector(-19000, y, 300), unreal.Vector(-19000, y, -100)),
                  'x_offset_down': tr(unreal.Vector(-18900, y, 300), unreal.Vector(-18900, y, -100))})
res['train_floor'] = floor
# splines
splines = []
for a in acts:
    for c in a.get_components_by_class(unreal.SplineComponent):
        L = c.get_spline_length(); pts=[]
        d = 0.0
        while d <= L:
            p = c.get_location_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD); pts.append((p.x,p.y,p.z)); d += 50
        splines.append((a.get_actor_label()+'.'+c.get_name(), pts))
# platform groups
groups = {}
for a in acts:
    l = a.get_actor_label()
    if 'Peron' in l and isinstance(a, unreal.StaticMeshActor):
        o,e = a.get_actor_bounds(False)
        if l.startswith('P3'): g='P3_Gol'
        elif l.startswith('P4'): g='P4_Dag'
        elif l.startswith('P5'): g='P5_Depo'
        elif o.y > 0: g='S1_Peron(+Y)'
        else: g='S2_Peron(-Y)'
        groups.setdefault(g, []).append((o,e))
out = {}
for g, lst in groups.items():
    mnx=min(o.x-e.x for o,e in lst); mxx=max(o.x+e.x for o,e in lst); mny=min(o.y-e.y for o,e in lst); mxy=max(o.y+e.y for o,e in lst); top=max(o.z+e.z for o,e in lst)
    cx=(mnx+mxx)/2; cy=(mny+mxy)/2
    # nearest spline sample within platform's long extent
    long_axis = 'y' if (mxy-mny) > (mxx-mnx) else 'x'
    best=None
    for name, pts in splines:
        for p in pts:
            if long_axis=='y' and mny<=p[1]<=mxy:
                dist = (mnx - p[0]) if p[0] < mnx else (p[0]-mxx if p[0]>mxx else 0)
            elif long_axis=='x' and mnx<=p[0]<=mxx:
                dist = (mny - p[1]) if p[1] < mny else (p[1]-mxy if p[1]>mxy else 0)
            else: continue
            if best is None or abs(dist) < abs(best[0]): best=(dist, name, [round(v,1) for v in p])
    out[g] = {'bbox_min':[mnx,mny], 'bbox_max':[mxx,mxy], 'top_z': top, 'length_cm': max(mxy-mny,mxx-mnx), 'width_cm': min(mxy-mny,mxx-mnx),
              'long_axis': long_axis, 'nearest_track_centerline': best and {'dist_from_edge_cm': round(best[0],1), 'spline': best[1], 'pt': best[2]},
              'gap_to_train_side_cm(assuming half-width 146.7)': best and round(best[0]-146.7,1)}
res['platform_groups'] = out
json.dump(res, open(OUT,'w'), indent=1, default=str)
print(json.dumps(res['train_mesh'], default=str)); print(json.dumps(out, indent=1))
