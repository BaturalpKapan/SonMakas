import unreal as u
RAY = ['Landscape', 'Landscape2', 'Landscape3', 'Landscape4', 'Ag_Zemin_-1_-1', 'Ag_Zemin_-1_0', 'Ag_Zemin_0_-2', 'Ag_Zemin_0_1', 'Ag_Zemin_1_1', 'Ag_Zemin_2_-1', 'Ag_Zemin_2_0']
LS = {a.get_actor_label(): a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if isinstance(a, u.Landscape)}
for lab in RAY:
    L = LS[lab]; t = L.get_actor_transform()
    out = []
    for e in L.get_edit_layers_bp():
        d = {'n': str(e.get_name_bp())}
        for p in ('weightmap_alpha', 'heightmap_alpha', 'visible', 'locked'):
            try: d[p] = e.get_editor_property(p)
            except Exception: d[p] = '?'
        out.append(d)
    print('EL', lab, 'loc', [round(v, 2) for v in (t.translation.x, t.translation.y, t.translation.z)], 'scale', [round(v, 3) for v in (t.scale3d.x, t.scale3d.y, t.scale3d.z)], 'rot', round(t.rotation.rotator().yaw, 3), out)
