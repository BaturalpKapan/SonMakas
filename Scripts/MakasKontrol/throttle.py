import unreal as u, json, pathlib
P = pathlib.Path(r'C:\Users\TR\Desktop\UnrealProjects\SonMakas\Scripts\MakasKontrol')
s = u.get_default_object(u.EditorPerformanceSettings)
cfg = json.loads((P / '_thr.json').read_text())
before = s.get_editor_property('throttle_cpu_when_not_foreground')
s.set_editor_property('throttle_cpu_when_not_foreground', cfg['value'])
print('MK_THR', before, '->', cfg['value'])
