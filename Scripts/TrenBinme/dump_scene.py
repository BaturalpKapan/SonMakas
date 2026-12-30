import unreal, json
OUT = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/TrenBinme/scene.json'
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = eas.get_all_level_actors()
def v(x): return [round(x.x,2),round(x.y,2),round(x.z,2)]
def r(x): return [round(x.pitch,2),round(x.yaw,2),round(x.roll,2)]
KEYS = ['peron','raybus','train','tren','sinyal','signal','makas','player','kulube','door','spline','ray']
data = {'world': unreal.UnrealEditorSubsystem().get_editor_world().get_path_name(), 'actors': [], 'other_classes': {}}
for a in acts:
    cls = a.get_class().get_name(); lab = a.get_actor_label()
    if not (any(k in lab.lower() or k in cls.lower() for k in KEYS) or cls in ('TargetPoint','PlayerStart','TrackSplineConnector')):
        data['other_classes'][cls] = data['other_classes'].get(cls,0)+1
        continue
    o, e = a.get_actor_bounds(False)
    d = {'label': lab, 'name': a.get_name(), 'class': cls, 'loc': v(a.get_actor_location()), 'rot': r(a.get_actor_rotation()),
         'scale': v(a.get_actor_scale3d()), 'bounds_origin': v(o), 'bounds_extent': v(e), 'components': []}
    if isinstance(a, unreal.StaticMeshActor):
        sm = a.static_mesh_component.static_mesh
        d['mesh'] = sm.get_path_name() if sm else None
        if sm:
            b = sm.get_bounding_box(); d['mesh_local_box'] = [v(b.min), v(b.max)]
    for c in a.get_components_by_class(unreal.ActorComponent):
        cd = {'name': c.get_name(), 'class': c.get_class().get_name()}
        if isinstance(c, unreal.SceneComponent):
            cd['world_loc'] = v(c.get_world_location()); cd['world_rot'] = r(c.get_world_rotation())
            cd['rel_loc'] = v(c.get_editor_property('relative_location'))
        if isinstance(c, unreal.BoxComponent):
            cd['box_extent_unscaled'] = v(c.get_unscaled_box_extent()); cd['box_extent_scaled'] = v(c.get_scaled_box_extent())
        if isinstance(c, unreal.SphereComponent):
            cd['sphere_radius'] = c.get_scaled_sphere_radius()
        if isinstance(c, unreal.StaticMeshComponent) and c.static_mesh:
            cd['mesh'] = c.static_mesh.get_path_name()
            try:
                bo = c.get_editor_property('bounds') if False else None
            except Exception: pass
            ob, ee = c.get_local_bounds()
            cd['local_bounds'] = [v(ob), v(ee)]
        if c.get_class().get_name() == 'PlatformDoor':
            try:
                hp = c.get_editor_property('HedefNokta'); cd['HedefNokta'] = hp.get_actor_label() if hp else None
            except Exception as ex: cd['HedefNokta_err'] = str(ex)
        if isinstance(c, unreal.SplineComponent):
            n = c.get_number_of_spline_points(); cd['spline_points'] = [v(c.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD)) for i in range(n)]
            cd['spline_length'] = c.get_spline_length()
        d['components'].append(cd)
    data['actors'].append(d)

# game mode / pawn / camera
gm = unreal.load_class(None, '/Game/Blueprints/SonMakasGameMode.SonMakasGameMode_C')
gmc = unreal.get_default_object(gm)
pawn_cls = gmc.get_editor_property('default_pawn_class')
data['game_mode'] = {'class': gm.get_path_name(), 'default_pawn': pawn_cls.get_path_name() if pawn_cls else None,
                     'pc': gmc.get_editor_property('player_controller_class').get_path_name()}
cam = {}
try:
    bp_path = pawn_cls.get_path_name().rsplit('.',1)[0]
    bp = unreal.load_asset(bp_path)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    for h in handles:
        dd = unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h)
        obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(dd)
        if obj is None: continue
        ent = {'class': obj.get_class().get_name()}
        if isinstance(obj, unreal.SceneComponent):
            ent['rel_loc'] = v(obj.get_editor_property('relative_location')); ent['rel_rot'] = r(obj.get_editor_property('relative_rotation'))
            ent['absolute_rotation'] = obj.get_editor_property('absolute_rotation')
        if isinstance(obj, unreal.SpringArmComponent):
            for p in ['target_arm_length','do_collision_test','enable_camera_lag','socket_offset','target_offset','use_pawn_control_rotation']:
                x = obj.get_editor_property(p); ent[p] = v(x) if hasattr(x,'x') else x
        if isinstance(obj, unreal.CameraComponent):
            for p in ['field_of_view','projection_mode','aspect_ratio','constrain_aspect_ratio','use_pawn_control_rotation']:
                x = obj.get_editor_property(p); ent[p] = str(x) if not isinstance(x,(int,float,bool)) else x
        if isinstance(obj, unreal.CapsuleComponent):
            ent['half_height'] = obj.get_unscaled_capsule_half_height(); ent['radius'] = obj.get_unscaled_capsule_radius()
        cam[obj.get_name()] = ent
except Exception as ex:
    cam['error'] = str(ex)
data['pawn_components'] = cam
json.dump(data, open(OUT,'w'), indent=1)
print('WROTE', len(data['actors']))
print(json.dumps(data['game_mode'])); print(json.dumps(cam, indent=1))
