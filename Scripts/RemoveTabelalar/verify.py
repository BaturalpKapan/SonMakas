import unreal as u
es = u.get_editor_subsystem(u.EditorActorSubsystem)
print('VERIFY_LEVEL', u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name())
print('VERIFY_TEXTRENDER', [a.get_actor_label() for a in es.get_all_level_actors() if isinstance(a, u.TextRenderActor)])
print('VERIFY_DIRTY_PACKAGES', [p.get_name() for p in u.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
