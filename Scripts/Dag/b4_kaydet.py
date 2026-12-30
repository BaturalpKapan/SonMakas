import unreal
dirty = [d for d in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages() if d.get_name().startswith('/Game/Cevre/Dag/')]
print('SAVE_ASSETS', unreal.EditorLoadingAndSavingUtils.save_packages(dirty, True), [d.get_name() for d in dirty])
print('SAVE_MAP', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
print('STILL_DIRTY', [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
print('LAMBA', len([a for a in sub.get_all_level_actors() if a.get_actor_label().startswith('DAG_TunelLamba_')]))
