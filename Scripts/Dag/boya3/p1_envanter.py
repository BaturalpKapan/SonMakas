import sys; sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3')
import importlib, bo3; importlib.reload(bo3)
import unreal, json
out = []
for a in bo3.acts:
    try: o, e = a.get_actor_bounds(False)
    except Exception: continue
    meshes = []
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        sm = c.get_editor_property('static_mesh')
        if sm: meshes.append(sm.get_name())
    ncomp = len(a.get_components_by_class(unreal.PrimitiveComponent))
    out.append(dict(label=a.get_actor_label(), cls=type(a).__name__, folder=str(a.get_folder_path()), o=[o.x,o.y,o.z], e=[e.x,e.y,e.z], meshes=sorted(set(meshes))[:6], nmesh=len(meshes), nspl=len(a.get_components_by_class(unreal.SplineComponent)), hidden=a.is_hidden_ed()))
json.dump(out, open(bo3.B3 + '/envanter_hepsi.json', 'w'), indent=0)
print(len(out))
for lab, L in bo3.LS.items():
    try:
        tl = L.get_editor_property('target_layers')
        print('TL', lab, sorted(str(k) for k in tl.keys()))
    except Exception as ex: print('TL err', lab, ex)
