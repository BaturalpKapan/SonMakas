import unreal
print([n for n in dir(unreal.AutomationLibrary) if 'stat' in n.lower() or 'frame' in n.lower()])
print([n for n in dir(unreal) if 'Performance' in n])
print([n for n in dir(unreal.LevelEditorSubsystem) if 'realtime' in n.lower() or 'viewport' in n.lower()])
print([n for n in dir(unreal.UnrealEditorSubsystem) if 'viewport' in n.lower() or 'realtime' in n.lower()])
