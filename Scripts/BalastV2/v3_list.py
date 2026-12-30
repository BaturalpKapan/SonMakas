import unreal as u
ls = [a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if isinstance(a, u.LandscapeProxy)]
print('LANDS', len(ls))
for a in ls:
    o, e = a.get_actor_bounds(False)
    print('L', a.get_actor_label(), type(a).__name__, str(a.get_folder_path()), [round(v) for v in (o.x - e.x, o.y - e.y, o.x + e.x, o.y + e.y)])
try:
    tb = u.get_editor_subsystem(u.EditorActorSubsystem)
except Exception as ex:
    pass
