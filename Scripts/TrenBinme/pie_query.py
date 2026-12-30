import unreal, json
OUT = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/TrenBinme/pie_camera.json'
gw = unreal.UnrealEditorSubsystem().get_game_world()
print('GW', gw)
pc = unreal.GameplayStatics.get_player_controller(gw, 0)
pcm = unreal.GameplayStatics.get_player_camera_manager(gw, 0)
pawn = pc.get_controlled_pawn() if pc else None
def v(x): return [round(x.x,1),round(x.y,1),round(x.z,1)]
def r(x): return [round(x.pitch,2),round(x.yaw,2),round(x.roll,2)]
d = {'pawn': pawn.get_name() if pawn else None, 'pawn_class': pawn.get_class().get_path_name() if pawn else None,
     'pawn_loc': v(pawn.get_actor_location()) if pawn else None,
     'view_target': pc.get_view_target().get_name() if pc.get_view_target() else None,
     'cam_loc': v(pcm.get_camera_location()), 'cam_rot': r(pcm.get_camera_rotation()), 'fov': pcm.get_fov_angle()}
if pawn:
    for c in pawn.get_components_by_class(unreal.SceneComponent):
        if isinstance(c,(unreal.CameraComponent, unreal.SpringArmComponent)):
            d[c.get_name()] = {'world_loc': v(c.get_world_location()), 'world_rot': r(c.get_world_rotation()), 'active': c.is_active(), 'attach': c.get_attach_parent().get_name() if c.get_attach_parent() else None}
            if isinstance(c, unreal.SpringArmComponent): d[c.get_name()]['arm'] = c.get_editor_property('target_arm_length')
            if isinstance(c, unreal.CameraComponent): d[c.get_name()]['fov'] = c.get_editor_property('field_of_view')
tr = [a for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.Actor) if 'Raybus' in a.get_name()]
d['train_runtime'] = [(a.get_name(), v(a.get_actor_location()), r(a.get_actor_rotation())) for a in tr]
json.dump(d, open(OUT,'w'), indent=1); print(json.dumps(d, indent=1))
