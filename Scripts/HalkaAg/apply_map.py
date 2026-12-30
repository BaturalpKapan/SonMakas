"""Run inside Unreal Python. Imports generated rails, applies the map, reloads and verifies it."""
import unreal as u
import json,pathlib,math,shutil,datetime,hashlib,traceback
W=pathlib.Path(__file__).parent;ROOT=W.parents[1]
MAP='/Game/Maps/TrainStatiton_Halka';FOLDER='/Game/Raylar/HalkaAg20261123'
plan=json.loads((W/'plan.json').read_text());manifest=json.loads((W/'manifest.json').read_text())
es=u.get_editor_subsystem(u.EditorActorSubsystem)
sp=u.SplineCoordinateSpace.WORLD
def v(p):return [p.x,p.y,p.z]
def vec(p):return u.Vector(*p)
def distance(a,b):return math.sqrt(sum((x-y)**2 for x,y in zip(a,b)))
def component(a,name):return next((c for c in a.get_components_by_class(u.ActorComponent) if c.get_class().get_name()==name),None)
def setprop(c,names,value):
 errors=[]
 for n in names:
  try:c.set_editor_property(n,value);return
  except Exception as error:errors.append(n+': '+str(error))
 raise RuntimeError('Cannot set property on '+c.get_name()+'; '+'; '.join(errors))
def getprop(c,names):
 for n in names:
  try:return c.get_editor_property(n)
  except Exception:pass
 raise RuntimeError('Property missing: '+str(names))
def spline_data(s):
 n=s.get_number_of_spline_points()
 return {'points':[v(s.get_location_at_spline_point(i,sp)) for i in range(n)],'tangents':[v(s.get_leave_tangent_at_spline_point(i,sp)) for i in range(n)]}
def actor_routes():
 out=[]
 for r in plan['routes']:
  if r['kind']!='automatic':continue
  if r['name']=='R_P2':
   # Both the P2 train and M05 return enter the shared curve after an 80 m straight.
   # This avoids trying to join an already-running spline in its middle.
   for name,start,end in [('R_P2_A',0,81),('R_P2_B',96,None)]:
    out.append(dict(name=name,points=r['points'][start:end],tangents=r['tangents'][start:end]))
  else:out.append(r)
 return out
def configure_spline(a,r):
 a.modify();s=a.get_component_by_class(u.SplineComponent);s.modify()
 s.set_override_construction_script(True)
 s.set_spline_points([vec(p) for p in r['points']],sp,False)
 for i,t in enumerate(r['tangents']):
  s.set_spline_point_type(i,u.SplinePointType.CURVE_CUSTOM_TANGENT,False)
  s.set_tangents_at_spline_point(i,vec(t),vec(t),sp,False)
 s.set_closed_loop(False,False);s.update_spline();s.set_override_construction_script(True)
 b=a.get_component_by_class(u.BoxComponent);b.modify()
 d=r['tangents'][0];length=math.sqrt(sum(x*x for x in d));d=[x/length for x in d]
 b.set_relative_scale3d(u.Vector(1,1,1));b.set_box_extent(u.Vector(1750,240,300),True)
 b.set_world_rotation(u.Rotator(pitch=0,yaw=math.degrees(math.atan2(d[1],d[0])),roll=0),False,False)
 b.set_world_location(vec([r['points'][0][0]-1800*d[0],r['points'][0][1]-1800*d[1],250]),False,False)

try:
 # DuplicateActors calls GUnrealEd, which is not initialized by PythonScriptCommandlet.
 assert '-run=pythonscript' not in u.SystemLibrary.get_command_line().lower(), 'Use -ExecutePythonScript (full editor), not -run=pythonscript.'
 print('NETWORK_STAGE preflight',flush=True)
 assert u.EditorLoadingAndSavingUtils.load_map(MAP)
 world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 actors={a.get_actor_label():a for a in es.get_all_level_actors()}
 switches=[a for a in actors.values() if a.get_class().get_path_name()=='/Game/BP_Makas01_YanHat.BP_Makas01_YanHat_C']
 assert len(switches)==5,('Expected five switches',len(switches))
 for a in switches:
  for name in ('TrackSwitchComponent','TrainDetectionComponent','TrackSwitchQTEComponent','MakasInfo'):
   assert component(a,name), (a.get_actor_label(),'missing',name)
  # EditDefaultsOnly settings are inherited from the class. Read them here;
  # setting even the same value on a level instance is rejected by Unreal.
  assert not getprop(component(a,'TrainDetectionComponent'),['automatic_route','b_automatic_route','bAutomaticRoute']), (a.get_actor_label(),'must use decision mode')
  assert getprop(component(a,'TrackSwitchQTEComponent'),['qte_widget_class','QTEWidgetClass']), (a.get_actor_label(),'QTE widget class is not assigned in Blueprint defaults')
 connector_class=u.load_class(None,'/Script/SonMakas.TrackSplineConnector');assert connector_class,'Build the project first'
 backup=ROOT/'Saved/HalkaAg20261123_Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S');backup.mkdir(parents=True,exist_ok=True)
 shutil.copy2(ROOT/'Content/Maps/TrainStatiton_Halka.umap',backup/'TrainStatiton_Halka.umap')
 before={a.get_actor_label():spline_data(a.get_component_by_class(u.SplineComponent)) for a in switches}
 protected={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Source').rglob('*') if p.is_file()}
 protected['Content/Maps/TrainStatiton.umap']=hashlib.sha256((ROOT/'Content/Maps/TrainStatiton.umap').read_bytes()).hexdigest()

 manager=u.InterchangeManager.get_interchange_manager_scripted();pipe=u.InterchangeGenericAssetsPipeline()
 pipe.get_editor_property('material_pipeline').set_editor_property('import_materials',False)
 pipe.get_editor_property('mesh_pipeline').set_editor_property('collision',False)
 meshes={}
 for i,p in enumerate(manifest['parts']):
  path=FOLDER+'/'+p['name']
  if not u.EditorAssetLibrary.does_asset_exist(path):
   args=u.ImportAssetParameters();args.set_editor_property('is_automated',True);args.set_editor_property('override_pipelines',[u.SoftObjectPath(pipe.get_path_name())])
   assert manager.import_asset(FOLDER,manager.create_source_data(str(ROOT/'Assetler/Raylar/HalkaAg20261123'/(p['name']+'.glb'))),args)
  mesh=u.load_asset(path);assert isinstance(mesh,u.StaticMesh)
  for j,slot in enumerate(mesh.get_editor_property('static_materials')):
   mat=u.load_asset('/Game/SM_DuzRay_6m/Materials/'+str(slot.material_slot_name));assert mat
   if mesh.get_material(j)!=mat:mesh.set_material(j,mat)
  ns=mesh.get_editor_property('nanite_settings')
  if ns.get_editor_property('enabled'):
   ns.set_editor_property('enabled',False);mesh.set_editor_property('nanite_settings',ns)
  assert u.EditorAssetLibrary.save_loaded_asset(mesh,True);meshes[p['name']]=mesh
  print('NETWORK_IMPORT',i+1,len(manifest['parts']))

 # Replace only the two bends' visuals; the other original loop actors are retained.
 for a in list(es.get_all_level_actors()):
  label=a.get_actor_label()
  if label.startswith(('SM_Halka_K04_','SM_Halka_K05_','SM_Ag_','Baglanti_R_','Ag_Tabela_')):es.destroy_actor(a)
 for old_label,new_label,key in [('Halka_K04','Halka_M04','K04'),('Halka_K05','Halka_M05','K05')]:
  a=actors.get(old_label) or actors.get(new_label);assert a
  a.modify();a.set_actor_label(new_label);a.set_folder_path('Halka20261123/01_Makaslar')
  a.set_editor_property('tags',[u.Name('Halka20261123'),u.Name(new_label[6:]),u.Name('QTE_Karar')])
  info=component(a,'MakasInfo')
  if key=='K04':duz='Kuzey dış hat — M05 / P1';ayrim='Ana halka — M05 / P1'
  else:duz='Batı dış hat — P2 dönüşü / P1';ayrim='Ana halka — P1'
  setprop(info,['duz_yol','DuzYol'],u.Text(duz))
  # Editor property writes may reconstruct Blueprint components; reacquire each time.
  setprop(component(a,'MakasInfo'),['ayrim','Ayrim'],u.Text(ayrim))
  # Decision mode and widget class stay inherited from the existing Blueprint.
  # Preserve the current main-loop spline exactly, even if properties reconstructed components.
  data=before.get(old_label) or before[new_label];configure_spline(a,data)

 for r in actor_routes():
  a=es.spawn_actor_from_class(connector_class,vec(r['points'][0]));assert a
  a.set_actor_label('Baglanti_'+r['name']);a.set_folder_path('HalkaAg20261123/01_Otomatik_Baglantilar')
  a.set_editor_property('tags',[u.Name('HalkaAg20261123'),u.Name('Otomatik_Baglanti'),u.Name(r['name'])])
  configure_spline(a,r)
 for p in manifest['parts']:
  a=es.spawn_actor_from_class(u.StaticMeshActor,vec(p['location']));a.set_actor_label(p['name']);a.set_folder_path('HalkaAg20261123/02_Raylar/'+p['route'])
  c=a.static_mesh_component;c.set_static_mesh(meshes[p['name']]);c.set_mobility(u.ComponentMobility.STATIC);c.set_collision_profile_name('NoCollision')

 # Extend the flat ground using copies of the existing flat landscape tile, retaining its materials.
 print('NETWORK_STAGE terrain',flush=True)
 landscapes=[a for a in es.get_all_level_actors() if isinstance(a,u.LandscapeProxy)]
 sample=actors.get('Landscape2');assert sample and isinstance(sample,u.LandscapeProxy)
 base_center,base_extent=sample.get_actor_bounds(False);tile=base_extent.x*2;assert tile>10000
 required=set()
 for r in plan['routes']:
  for p in r['points']:
   if any(abs(p[0]-a.get_actor_bounds(False)[0].x)<a.get_actor_bounds(False)[1].x-500 and abs(p[1]-a.get_actor_bounds(False)[0].y)<a.get_actor_bounds(False)[1].y-500 for a in landscapes):continue
   required.add((math.floor((p[0]-base_center.x+tile/2)/tile),math.floor((p[1]-base_center.y+tile/2)/tile)))
 for ix,iy in sorted(required):
  center=[base_center.x+ix*tile,base_center.y+iy*tile]
  if any(abs(a.get_actor_bounds(False)[0].x-center[0])<100 and abs(a.get_actor_bounds(False)[0].y-center[1])<100 for a in landscapes):continue
  label=f'Ag_Zemin_{ix}_{iy}'
  print('NETWORK_TERRAIN_COPY',label,flush=True)
  a=es.duplicate_actor(sample,world,u.Vector(ix*tile,iy*tile,0));assert a
  a.set_actor_label(label);a.set_folder_path('HalkaAg20261123/03_Zemin');landscapes.append(a)

 for label,text,p in [('M04','M04 | DUZ: KUZEY DIS HAT | YAN: ANA HALKA',[63200,-1000,220]),('M05','M05 | DUZ: BATI DIS HAT | YAN: P1',[-9000,24200,220]),('P2','P2 CIKIS | BATI DONUSU -> P1',[-20200,-18000,220]),('P3','P3 CIKIS | GUNEY HATTI -> M03',[-17127,-44500,220]),('P4','P4 CIKIS | DOGU DONUSU -> P5',[58000,-53300,220])]:
  a=es.spawn_actor_from_class(u.TextRenderActor,vec(p),u.Rotator(90,0,0));a.set_actor_label('Ag_Tabela_'+label);a.set_folder_path('HalkaAg20261123/04_Tabelalar')
  c=a.get_component_by_class(u.TextRenderComponent);c.set_text(u.Text(text));c.set_world_size(130);c.set_text_render_color(u.Color(235,220,175,255))
 print('NETWORK_STAGE save_and_reload',flush=True)
 assert u.EditorLoadingAndSavingUtils.save_map(world,MAP)
 u.EditorLoadingAndSavingUtils.new_blank_map(False)
 assert u.EditorLoadingAndSavingUtils.load_map(MAP)
 actors={a.get_actor_label():a for a in es.get_all_level_actors()}
 print('NETWORK_STAGE verify',flush=True)
 for old,data in before.items():
  label={'Halka_K04':'Halka_M04','Halka_K05':'Halka_M05'}.get(old,old)
  actual=spline_data(actors[label].get_component_by_class(u.SplineComponent))
  assert len(actual['points'])==len(data['points'])
  for key in ('points','tangents'):
   assert max(distance(a,b) for a,b in zip(actual[key],data[key]))<.02,(label,key)
 verified=[]
 for r in actor_routes():
  a=actors['Baglanti_'+r['name']];s=a.get_component_by_class(u.SplineComponent);actual=spline_data(s)
  assert a.get_class()==connector_class
  assert not component(a,'TrackSwitchComponent') and not component(a,'TrackSwitchQTEComponent')
  assert getprop(component(a,'TrainDetectionComponent'),['automatic_route','b_automatic_route','bAutomaticRoute'])
  assert len(actual['points'])==len(r['points'])
  for key in ('points','tangents'):assert max(distance(p,q) for p,q in zip(actual[key],r[key]))<.02,(r['name'],key)
  b=a.get_component_by_class(u.BoxComponent);direction=s.get_direction_at_spline_point(0,sp)
  assert sum(x*y for x,y in zip(v(b.get_forward_vector()),v(direction)))>.99999
  verified.append({'actor':a.get_actor_label(),'length_cm':s.get_spline_length(),'no_qte':True})
 for p in manifest['parts']:
  a=actors[p['name']];assert distance(v(a.get_actor_location()),p['location'])<.02
  assert a.static_mesh_component.static_mesh.get_num_triangles(0)>0
 for path,h in protected.items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h,path
 report={'map':MAP,'backup':str(backup),'five_switches':True,'original_loop_preserved':True,'automatic_connectors':verified,'new_mesh_parts':len(manifest['parts']),'source_and_original_map_unchanged_by_placement':True,'reloaded_from_disk':True,'runtime_gameplay_tested':False}
 (W/'applied_verified.json').write_text(json.dumps(report,indent=2));(ROOT/'Assetler/Raylar/HalkaAg20261123/Dogrulama.json').write_text(json.dumps(report,indent=2))
 print('NETWORK_APPLY_VERIFY_OK',MAP)
except:
 (W/'apply_error.txt').write_text(traceback.format_exc());raise
