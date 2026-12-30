import unreal, json
# READ-ONLY: measure heights on both sides of the Landscape3 / Ag_Zemin_2_-1 seam (X=75970)
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts = sub.get_all_level_actors()
LS = [a for a in acts if isinstance(a, unreal.LandscapeProxy)]
print('LS', [(a.get_actor_label(), type(a).__name__) for a in LS])
A = [a for a in LS if a.get_actor_label() == 'Landscape3']
B = [a for a in LS if a.get_actor_label() == 'Ag_Zemin_2_-1']
print('A', A, 'B', B)
A, B = A[0], B[0]
for L in (A, B):
    print(L.get_actor_label(), L.get_actor_location(), L.get_actor_scale3d(),
          'gha' if hasattr(L, 'get_height_at_location') else 'no gha')
    for k in ['collision_mip_level', 'simple_collision_mip_level', 'max_lod_level', 'lod_distribution_setting', 'lod0_distribution_setting', 'lod0_screen_size', 'component_screen_size_to_use_sub_sections']:
        try: print('  ', k, L.get_editor_property(k))
        except Exception as e: pass
    try:
        print('  layers', [ (l.get_editor_property('name') if hasattr(l,'get_editor_property') else l) for l in L.get_editor_property('edit_layers')])
    except Exception as e: print('  layers err', e)
others = [a for a in LS if a not in (A, B)]
VIS = unreal.TraceTypeQuery.ECC_VISIBILITY
def h(x, y, keep):
    ign = [a for a in LS if a is not keep]
    rs = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x, y, 50000), unreal.Vector(x, y, -50000), VIS, True, ign, unreal.DrawDebugTrace.NONE, True)
    for hh in (rs or []):
        t = hh.to_tuple()
        if t[9] == keep: return round(t[5].z, 2)
    return None
E = 0.5
rows = []
for y in range(-56000, -23999, 100):
    a1 = h(75960, y, A); a2 = h(75970 - E, y, A); b1 = h(75970 + E, y, B); b2 = h(75980, y, B)
    d = None if (a2 is None or b1 is None) else round(b1 - a2, 2)
    rows.append([y, a1, a2, b1, b2, d])
json.dump({'cols': ['y', 'A_75960', 'A_75969.5', 'B_75970.5', 'B_75980', 'B_minus_A_at_edge'], 'rows': rows},
          open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/dikis_olcum.json', 'w'))
none = sum(1 for r in rows if None in r[1:5])
print('ROWS', len(rows), 'with None', none)
print('DONE')
