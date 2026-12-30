import unreal as u
for mp in ['/Game/SM_IstasyonSinyali/StaticMeshes/SM_IstasyonSinyali','/Game/SM_IstasyonSinyali_S2/StaticMeshes/SM_IstasyonSinyali_S2','/Game/Isaretler/Binis/SM_TrenBinisIsareti']:
    m=u.load_asset(mp); print('MESH',mp, 'sections', m.get_num_sections(0), 'bbox', m.get_bounding_box().min, m.get_bounding_box().max)
    for s in range(m.get_num_sections(0)):
        v,t,n,uv,tg=u.ProceduralMeshLibrary.get_section_from_static_mesh(m,0,s)
        if not v: continue
        cx=sum(p.x for p in v)/len(v); cy=sum(p.y for p in v)/len(v); cz=sum(p.z for p in v)/len(v)
        nx=sum(q.x for q in n)/len(n); ny=sum(q.y for q in n)/len(n); nz=sum(q.z for q in n)/len(n)
        mi=m.get_section_info if False else None
        print('  sec',s,'verts',len(v),'c(%.1f,%.1f,%.1f) avgN(%.2f,%.2f,%.2f)'%(cx,cy,cz,nx,ny,nz), 'minmax y %.1f %.1f x %.1f %.1f'%(min(p.y for p in v),max(p.y for p in v),min(p.x for p in v),max(p.x for p in v)))
    try:
        print('  mats', [ (i,str(sm.material_slot_name)) for i,sm in enumerate(m.static_materials)])
    except Exception as e: print(e)
acts=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
L=[a for a in acts if isinstance(a,u.StationSignal) and a.get_actor_label()=='SM_IstasyonSinyali_Blueprint'][0]
c=L.get_component_by_class(u.BoardingMarkerComponent)
print('BMC', c, c.get_editor_property('creation_method'), 'tick', c.get_editor_property('primary_component_tick').get_editor_property('start_with_tick_enabled'), 'auto_activate', c.get_editor_property('auto_activate'))
d=u.get_default_object(u.BoardingMarkerComponent)
for p in ['auto_activate','component_tags','is_editor_only','replicates','asset_user_data']:
    try: print('  ',p, c.get_editor_property(p), '| default', d.get_editor_property(p))
    except Exception as e: print('  ',p,'ERR',e)
for a in acts:
    if isinstance(a,u.StationSignal):
        for cc in a.get_components_by_class(u.ActorComponent):
            print(a.get_actor_label(), cc.get_name(), cc.get_editor_property('creation_method'))
