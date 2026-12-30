import unreal
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sub.get_all_level_actors():
    if a.get_actor_label() == 'CIM5_OLCUM' or isinstance(a, unreal.SceneCapture2D): print('destroy', a.get_actor_label()); sub.destroy_actor(a)
