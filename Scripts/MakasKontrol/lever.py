import unreal as u
actors = u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
for a in actors:
    if a.get_actor_label() == 'BP_MakasKolu_Acik':
        for c in a.get_components_by_class(u.ActorComponent):
            if c.get_class().get_name() == 'TrackSwitchLeverComponent':
                m = c.get_editor_property('MakasAktoru'); t = None; print('MK_LEVER_TARGET', m.get_actor_label() if m else None, m.get_actor_location() if m else None)
                pass
        print('MK_LEVER_COMPS', [(c.get_name(), c.get_class().get_name()) for c in a.get_components_by_class(u.ActorComponent)])
