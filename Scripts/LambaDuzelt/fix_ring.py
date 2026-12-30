import unreal as u, json
OUT=r'C:\Users\TR\Desktop\UnrealProjects\SonMakas\Scripts\LambaDuzelt'
acts=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
lamps={a.get_actor_label():a for a in acts if isinstance(a,u.StationSignal)}
def comp(a,tag): return [c for c in a.get_components_by_class(u.SceneComponent) if tag in [str(t) for t in c.component_tags]][0]
rep=json.load(open(OUT+r'\degisiklik_raporu.json'))
with u.ScopedEditorTransaction('Halka goreli konum duzeltme'):
    for lab,a in lamps.items():
        rg=comp(a,'BoardingMarker'); rg.modify()
        rg.set_relative_location_and_rotation(u.Vector(0.0,-80.869,12.13),u.Rotator(0,0,0),False,False)
        wl=rg.get_world_location(); rl=rg.relative_location
        rep['lamps'][lab]['after']['ring_rel']=[round(rl.x,3),round(rl.y,3),round(rl.z,3)]
        rep['lamps'][lab]['after']['ring_world']=[round(wl.x,3),round(wl.y,3),round(wl.z,3)]
        rep['lamps'][lab]['after']['ring_world_yaw']=round(rg.get_world_rotation().yaw,3)
        bm=[c.get_name() for c in a.get_components_by_class(u.BoardingMarkerComponent)]
        rep['lamps'][lab]['after']['BoardingMarkerComponents']=bm
        print(lab,'ring world',rep['lamps'][lab]['after']['ring_world'],'leaving',rep['lamps'][lab]['after']['leaving_world'],'yaw',a.get_actor_rotation().yaw,'BMC',bm)
json.dump(rep,open(OUT+r'\degisiklik_raporu.json','w'),indent=1)
print('SAVE', u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level())
