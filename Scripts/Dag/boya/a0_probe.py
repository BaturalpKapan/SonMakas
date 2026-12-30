import unreal
acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print('WORLD', world.get_path_name())
for lab in ['Landscape3', 'Ag_Zemin_2_-1']:
    L = [a for a in acts if a.get_actor_label() == lab][0]
    print(lab, type(L).__name__, L.get_path_name(), L.get_actor_location(), L.get_actor_scale3d())
    print('  pkg', L.get_package().get_name() if hasattr(L,'get_package') else '?', L.get_outer().get_path_name())
    for i, e in enumerate(L.get_edit_layers_bp()):
        print('  EL', i, e.get_name_bp(), e.get_editor_property('visible') if True else '')
    try:
        tl = L.get_editor_property('target_layers')
        print('  TL', list(tl.keys()) if hasattr(tl,'keys') else tl)
    except Exception as ex: print('  TL err', ex)
    try: print('  mat', L.get_editor_property('landscape_material'))
    except Exception as ex: print(ex)
print([n for n in dir(L) if 'weight' in n.lower() or 'layer' in n.lower() or 'import' in n.lower() or 'export' in n.lower()])
