import unreal
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, unreal.CineCameraActor):
        p = a.get_attach_parent_actor()
        print('CAM', a.get_name(), a.get_actor_label(), a.get_actor_location(), 'parent', p.get_actor_label() if p else None, 'editorOnly', a.get_editor_property('is_editor_only_actor'), 'hidden', a.get_editor_property('hidden'), 'tags', a.tags, 'level', a.get_level().get_outer().get_name())
