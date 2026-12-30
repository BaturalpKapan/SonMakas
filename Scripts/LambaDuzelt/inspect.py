import unreal as u, json
w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
print('WORLD', w.get_path_name())
acts = u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
out=[]
for a in acts:
    if not isinstance(a, u.StationSignal): continue
    t=a.get_actor_transform()
    d={'label':a.get_actor_label(),'name':a.get_name(),'class':a.get_class().get_path_name(),
       'loc':[t.translation.x,t.translation.y,t.translation.z],'rot':[a.get_actor_rotation().roll,a.get_actor_rotation().pitch,a.get_actor_rotation().yaw],
       'scale':[t.scale3d.x,t.scale3d.y,t.scale3d.z],'parent':str(a.get_attach_parent_actor().get_actor_label()) if a.get_attach_parent_actor() else None,'comps':[]}
    for c in a.get_components_by_class(u.ActorComponent):
        e={'name':c.get_name(),'cls':c.get_class().get_name(),'tags':[str(x) for x in c.component_tags]}
        try: e['creation']=str(c.get_editor_property('creation_method'))
        except Exception: pass
        if isinstance(c,u.SceneComponent):
            e['rel_loc']=[c.relative_location.x,c.relative_location.y,c.relative_location.z]
            r=c.relative_rotation; e['rel_rot']=[r.roll,r.pitch,r.yaw]
            s=c.relative_scale3d; e['rel_scale']=[s.x,s.y,s.z]
            e['attach']=c.get_attach_parent().get_name() if c.get_attach_parent() else None
            wl=c.get_world_location(); e['world']=[wl.x,wl.y,wl.z]
        if isinstance(c,u.StaticMeshComponent):
            e['mesh']=str(c.static_mesh.get_path_name()) if c.static_mesh else None
            e['hidden_in_game']=c.get_editor_property('hidden_in_game')
        d['comps'].append(e)
    out.append(d)
# train path
for a in acts:
    if a.get_class().get_name().find('Train')>=0 or 'Raybus' in a.get_class().get_name() or 'Spline' in a.get_class().get_name():
        print('OTHER', a.get_actor_label(), a.get_class().get_name(), a.get_actor_location())
json.dump(out, open(r'C:\Users\TR\Desktop\UnrealProjects\SonMakas\Scripts\LambaDuzelt\scene_before.json','w'), indent=1)
print(json.dumps(out, indent=1))
