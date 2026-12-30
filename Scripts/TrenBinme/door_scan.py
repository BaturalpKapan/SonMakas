import unreal, json
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def tr(a,b):
    h = unreal.SystemLibrary.line_trace_single(world, a, b, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    return round(t[4].x,1) if t and t[0] and t[9] and 'Raybus' in t[9].get_actor_label() else None
rows=[]
for y in range(8150, 10800, 10):
    rows.append((y, tr(unreal.Vector(-18500,y,250), unreal.Vector(-19300,y,250)), tr(unreal.Vector(-18500,y,180), unreal.Vector(-19300,y,180))))
# also far side
far=[(y, tr(unreal.Vector(-19500,y,250), unreal.Vector(-18600,y,250))) for y in range(8150,10800,10)]
json.dump({'platform_side_z250_z180':rows,'track_side_z250':far}, open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/TrenBinme/door_scan.json','w'))
print('ok')
