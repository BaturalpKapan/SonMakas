import unreal
acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
print('LEVEL', unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())
print('DIRTY', [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
for a in acts:
    if isinstance(a, unreal.LandscapeProxy):
        m = a.get_editor_property('landscape_material')
        t = a.get_actor_transform()
        comps = a.get_components_by_class(unreal.LandscapeComponent)
        o, e = a.get_actor_bounds(False)
        try: el = [x.get_name_bp() for x in a.get_edit_layers_bp()]
        except Exception as ex: el = str(ex)
        print('LS|%s|%s|%s|loc=%s|scale=%s|rot=%s|ncomp=%d|bounds o=%s e=%s|layers=%s|lod=%s' % (a.get_actor_label(), type(a).__name__, m.get_name() if m else None, t.translation, t.scale3d, t.rotation.rotator(), len(comps), o, e, el, a.get_editor_property('lod_group_key')))
        try:
            c = comps[0]
            print('   compsize', c.get_editor_property('component_size_quads'), c.get_editor_property('subsection_size_quads'), c.get_editor_property('section_base_x'), c.get_editor_property('section_base_y'))
        except Exception as ex: print('  comp err', ex)
