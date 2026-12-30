import unreal
EAL = unreal.EditorAssetLibrary
for a in EAL.list_assets('/Game/Cevre/Dag', recursive=True, include_folder=True):
    print('ASSET', a)
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
seen = set()
for a in sub.get_all_level_actors():
    l = a.get_actor_label()
    if l.startswith('DAG_Tunel_Tup_01') or l.startswith('DAG_Tunel_Agzi'):
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            m = c.static_mesh
            print('ACTOR', l, m.get_path_name() if m else None, a.get_actor_location(), a.get_actor_rotation(), a.get_actor_scale3d())
            if m and m.get_path_name() not in seen:
                seen.add(m.get_path_name())
                pkg = m.get_outermost()
                print('  PKG', pkg.get_name(), 'dirty', pkg.is_dirty() if hasattr(pkg, 'is_dirty') else '?')
                for i, sm in enumerate(m.static_materials):
                    print('  SLOT', i, sm.material_slot_name, sm.material_interface.get_path_name() if sm.material_interface else None)
                ad = m.get_editor_property('asset_import_data')
                print('  IMPORTDATA', type(ad).__name__, ad.get_first_filename() if ad else None)
                b = m.get_bounding_box(); print('  BOUNDS', b.min, b.max)
