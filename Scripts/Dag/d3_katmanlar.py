import unreal
# READ-ONLY: list edit layers of the two seam landscapes
acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print('WP', world.get_world_partition() if hasattr(world,'get_world_partition') else '?')
for lab in ['Landscape3', 'Ag_Zemin_2_-1']:
    L = [a for a in acts if a.get_actor_label() == lab][0]
    for i, e in enumerate(L.get_edit_layers_bp()):
        props = {}
        for k in ['layer_name', 'name', 'visible', 'locked', 'alpha_heightmap', 'heightmap_alpha', 'b_visible', 'b_locked']:
            try: props[k] = e.get_editor_property(k)
            except Exception: pass
        print(lab, i, type(e).__name__, props)
print('DONE')
e = L.get_edit_layers_bp()[1]
print([n for n in dir(e) if not n.startswith('_')])
for lab in ['Landscape3', 'Ag_Zemin_2_-1']:
    L = [a for a in acts if a.get_actor_label() == lab][0]
    for i, e in enumerate(L.get_edit_layers_bp()):
        for nm in ['Dag', 'dag', 'DAG', 'Layer', 'Base']:
            g = L.get_edit_layer_by_name_bp(nm)
            if g == e: print(lab, i, 'name ==', nm)
        print(lab, i, e.get_name())
for lab in ['Landscape3', 'Ag_Zemin_2_-1']:
    L = [a for a in acts if a.get_actor_label() == lab][0]
    print(lab, [e.get_name_bp() for e in L.get_edit_layers_bp()])
