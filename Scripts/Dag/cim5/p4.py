import unreal
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sub.get_all_level_actors():
    if isinstance(a, unreal.InstancedFoliageActor): a.set_is_temporarily_hidden_in_editor(False); print('ifa shown')
