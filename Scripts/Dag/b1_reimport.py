import unreal, os
proj = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def snap():
    return {a.get_actor_label(): (a.get_actor_location(), a.get_actor_rotation(), a.get_actor_scale3d())
            for a in sub.get_all_level_actors() if a.get_actor_label().startswith(('DAG_Tunel_Tup_', 'DAG_Tunel_Agzi_'))}
before = snap()
tasks = []
for n in ['SM_Tunel_Tup_6m', 'SM_Tunel_Agzi']:
    t = unreal.AssetImportTask()
    t.filename = os.path.join(proj, 'Assetler', 'Dag', 'Tunel', n + '.glb')
    t.destination_path = '/Game/Cevre/Dag/Tunel'
    t.automated = True; t.save = False; t.replace_existing = True
    tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
for t in tasks: print('IMPORTED', list(t.imported_object_paths))
for n in ['SM_Tunel_Tup_6m', 'SM_Tunel_Agzi']:
    m = unreal.load_asset('/Game/Cevre/Dag/Tunel/%s/StaticMeshes/%s' % (n, n))
    b = m.get_bounding_box(); print('BOUNDS', n, b.min, b.max, 'lods', m.get_num_lods())
    for i, sm in enumerate(m.static_materials):
        print('  SLOT', i, sm.material_slot_name, sm.material_interface.get_path_name() if sm.material_interface else None)
    for s in range(m.get_num_sections(0)):
        print('  SEC', s, m.get_section_from_static_mesh(0, s) if hasattr(m, 'get_section_from_static_mesh') else '')
print('ASSETS', [a for a in unreal.EditorAssetLibrary.list_assets('/Game/Cevre/Dag/Tunel', recursive=True) if 'Balast' in a or 'Tup' in a or 'Agzi' in a])
after = snap()
for k, v in before.items():
    w = after.get(k)
    if w is None or (v[0] - w[0]).length() > 0.01 or abs(v[1].yaw - w[1].yaw) > 0.001: print('MOVED', k, v, w)
print('ACTORS', len(before), len(after))
