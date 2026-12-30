import sys, json
sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya')
import importlib, bo; importlib.reload(bo)
import unreal
from collections import Counter
X0, X1, Y0, Y1 = 25570-500, 126370+500, -75606-500, -25206+500
out = []; cnt = Counter()
for a in bo.acts:
    try:
        o, e = a.get_actor_bounds(False)
    except Exception: continue
    if o.x + e.x < X0 or o.x - e.x > X1 or o.y + e.y < Y0 or o.y - e.y > Y1: continue
    cls = type(a).__name__
    comps = a.get_components_by_class(unreal.PrimitiveComponent)
    cc = Counter(type(c).__name__ for c in comps)
    out.append(dict(label=a.get_actor_label(), cls=cls, folder=str(a.get_folder_path()), o=[o.x,o.y,o.z], e=[e.x,e.y,e.z], comps=dict(cc)))
    cnt[cls] += 1
json.dump(out, open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya/envanter.json','w'), indent=0)
print(cnt, len(out))
