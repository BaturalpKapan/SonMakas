import unreal, json
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/cim5'
a = json.load(open(D + '/_eski_kamera.json'))
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
ues.set_level_viewport_camera_info(unreal.Vector(*a['loc']), unreal.Rotator(roll=a['rot'][2], pitch=a['rot'][0], yaw=a['rot'][1]))
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
print('cam', a, 'LEFT caps', [x.get_actor_label() for x in sub.get_all_level_actors() if isinstance(x, unreal.SceneCapture2D)])
