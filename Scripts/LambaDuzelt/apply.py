import unreal as u, json, math
OUT=r'C:\Users\TR\Desktop\UnrealProjects\SonMakas\Scripts\LambaDuzelt'
w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert 'TrainStatiton_Halka' in w.get_path_name()
assert not u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor()
acts=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
lamps={a.get_actor_label():a for a in acts if isinstance(a,u.StationSignal)}
# label: (track axis, track coord, backward unit b (toward arriving train), platform-side unit p, target yaw)
# Lamp lens faces local +Y, so yaw is chosen so local +Y == b.
CFG={
 'SM_IstasyonSinyali_Blueprint': ('x',-19000.0,(0,1),(1,0),0.0),
 'SM_IstasyonSinyali_Blueprint2':('x',-19000.0,(0,1),(1,0),0.0),
 'P3_Gol_IstasyonSinyali':       ('x',-15927.0,(0,1),(1,0),0.0),
 'P4_Dag_IstasyonSinyali':       ('y',-52000.0,(-1,0),(0,1),90.0),
 'P5_Depo_IstasyonSinyali':      ('x',62000.0,(0,-1),(1,0),180.0),
}
def comp(a,tag): return [c for c in a.get_components_by_class(u.SceneComponent) if tag in [str(t) for t in c.component_tags]][0]
def v(x): return [round(x.x,3),round(x.y,3),round(x.z,3)]
def snap(a):
    s=comp(a,'TrainLeavingPoint'); r=comp(a,'BoardingMarker'); rot=a.get_actor_rotation()
    return {'actor_loc':v(a.get_actor_location()),'actor_rot_pry':[round(rot.pitch,4),round(rot.yaw,4),round(rot.roll,4)],
            'leaving_rel':v(s.relative_location),'leaving_world':v(s.get_world_location()),
            'ring_rel':v(r.relative_location),'ring_world':v(r.get_world_location()),'ring_world_yaw':round(r.get_world_rotation().yaw,3),
            'has_BoardingMarkerComponent': a.get_component_by_class(u.BoardingMarkerComponent) is not None}
# reference from lamp 1, expressed in track frame
L1=lamps['SM_IstasyonSinyali_Blueprint']; ax,tc,b,p,_=CFG['SM_IstasyonSinyali_Blueprint']
lp=L1.get_actor_location(); sw=comp(L1,'TrainLeavingPoint').get_world_location()
REF_ALONG=(sw.x-lp.x)*b[0]+(sw.y-lp.y)*b[1]          # behind lamp, toward arrival
REF_LAT=(sw.x-tc) if ax=='x' else (sw.y-tc)          # from track centreline, platform side
REF_LAT*= (p[0] if ax=='x' else p[1])
REF_DZ=sw.z-lp.z
REF_RING_REL=comp(L1,'BoardingMarker').relative_location
print('REF along %.3f lat %.3f dz %.3f ringrel %s'%(REF_ALONG,REF_LAT,REF_DZ,v(REF_RING_REL)))
report={'reference':{'along_from_lamp':REF_ALONG,'lateral_from_track':REF_LAT,'dz':REF_DZ,'ring_rel_to_leaving':v(REF_RING_REL)},'lamps':{}}
sds=u.get_engine_subsystem(u.SubobjectDataSubsystem)
with u.ScopedEditorTransaction('Istasyon lambalari duzeltme') as t:
    for lab,(ax,tc,b,p,yaw) in CFG.items():
        a=lamps[lab]; before=snap(a); a.modify()
        r=a.get_actor_rotation()
        if abs(((r.yaw-yaw)+180)%360-180)>0.01:
            a.set_actor_rotation(u.Rotator(pitch=r.pitch,yaw=yaw,roll=r.roll),False)
        lp=a.get_actor_location()
        if ax=='x': tgt=u.Vector(tc+p[0]*REF_LAT, lp.y+b[1]*REF_ALONG, lp.z+REF_DZ)
        else:       tgt=u.Vector(lp.x+b[0]*REF_ALONG, tc+p[1]*REF_LAT, lp.z+REF_DZ)
        s=comp(a,'TrainLeavingPoint'); s.modify(); s.set_world_location(tgt,False,False)
        rg=comp(a,'BoardingMarker'); rg.modify(); rg.set_editor_property('relative_location',REF_RING_REL); rg.set_editor_property('relative_rotation',u.Rotator(0,0,0))
        added=False
        if a.get_component_by_class(u.BoardingMarkerComponent) is None:
            hs=sds.k2_gather_subobject_data_for_instance(a)
            h,fail=sds.add_new_subobject(u.AddNewSubobjectParams(parent_handle=hs[0],new_class=u.BoardingMarkerComponent,blueprint_context=None))
            print(lab,'add comp fail_reason=',fail)
            try: sds.rename_subobject(h,'BoardingMarker')
            except Exception as e: print('rename err',e)
            added=True
        a.post_edit_change() if hasattr(a,'post_edit_change') else None
        after=snap(a)
        report['lamps'][lab]={'before':before,'after':after,'added_BoardingMarkerComponent':added}
        print(lab, json.dumps({'before':before,'after':after,'added':added}))
json.dump(report,open(OUT+r'\degisiklik_raporu.json','w'),indent=1)
print('SAVE', u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level())
