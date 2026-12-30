# top-down trace raster of placed objects (landscapes ignored) over L3+AgZemin grid
import sys, json, time
sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya')
import importlib, bo; importlib.reload(bo)
import unreal
env = json.load(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya/envanter.json'))
lands = [a for a in bo.acts if isinstance(a, unreal.LandscapeProxy)]
ign = list(lands) + [a for a in bo.acts if a.get_actor_label() in ('SM_SkySphere', 'WaterZone')]
boxes = [x for x in env if x['cls'] not in ('Landscape', 'WaterZone', 'TargetPoint', 'PointLight') and x['label'] != 'SM_SkySphere' and x['e'][0] < 30000]
X0, Y0 = 25570.0, -75605.86
NX, NY = 1009, 505
cells = set()
for b in boxes:
    i0 = max(0, int((b['o'][0]-b['e'][0]-X0)//100)); i1 = min(NX-1, int((b['o'][0]+b['e'][0]-X0)//100)+1)
    j0 = max(0, int((b['o'][1]-b['e'][1]-Y0)//100)); j1 = min(NY-1, int((b['o'][1]+b['e'][1]-Y0)//100)+1)
    for j in range(j0, j1+1):
        for i in range(i0, i1+1): cells.add((i, j))
print('cells', len(cells))
VIS = unreal.TraceTypeQuery.ECC_VISIBILITY
names = {}; res = []
t = time.time()
for (i, j) in sorted(cells):
    x = X0 + 100*i; y = Y0 + 100*j
    hit = unreal.SystemLibrary.line_trace_single(bo.world, unreal.Vector(x, y, 30000), unreal.Vector(x, y, -30000), VIS, True, ign, unreal.DrawDebugTrace.NONE, True)
    if hit is None: continue
    tp = hit.to_tuple()
    if not tp[0]: continue
    a = tp[9]
    lab = a.get_actor_label() if a else '?'
    k = names.setdefault(lab, len(names))
    res.append((i, j, k, round(tp[4].z, 1)))
json.dump(dict(names=names, hits=res), open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya/iz.json', 'w'))
print('hits', len(res), 'sec', round(time.time()-t, 1), names)
