import unreal
unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(unreal.Vector(63777.386283, -67902.979599, 8208.080032), unreal.Rotator(roll=0, pitch=-22.1999, yaw=-1353.018971))
print('DIRTY', [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
