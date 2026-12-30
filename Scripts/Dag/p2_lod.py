import unreal
exec(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/f_ortak.py').read())
allls = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if isinstance(a, unreal.LandscapeProxy)]
for a in allls:
    print(a.get_actor_label(), 'lod_group_key', a.get_editor_property('lod_group_key'), 'loc', a.get_actor_location(), 'scale', a.get_actor_scale3d())
for lab, L in LS.items():
    c = L.get_components_by_class(unreal.LandscapeComponent)[0]
    for p in ['component_size_quads', 'subsection_size_quads', 'num_subsections']:
        try: print(lab, p, c.get_editor_property(p))
        except Exception as e: print(lab, p, 'ERR')
