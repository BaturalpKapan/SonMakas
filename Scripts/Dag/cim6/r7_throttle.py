import unreal, sys
s = unreal.get_default_object(unreal.EditorPerformanceSettings)
print("THROTTLE_BEFORE", s.get_editor_property('throttle_cpu_when_not_foreground'))
v = open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/cim6/_thr.txt').read().strip()
if v in ('0', '1'):
    s.set_editor_property('throttle_cpu_when_not_foreground', v == '1')
print("THROTTLE_NOW", s.get_editor_property('throttle_cpu_when_not_foreground'))
