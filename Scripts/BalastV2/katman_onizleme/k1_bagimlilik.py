# READ-ONLY: landscape materials, layer infos, dependency tree, ballast-named assets
import unreal as u, json
W='C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BalastV2/katman_onizleme'
ar=u.AssetRegistryHelpers.get_asset_registry()
sub=u.get_editor_subsystem(u.EditorActorSubsystem)
out={'landscapes':{}, 'deps':{}, 'names':[]}
mats=set()
for a in sub.get_all_level_actors():
    if isinstance(a,(u.Landscape,u.LandscapeStreamingProxy,u.LandscapeProxy)):
        m=a.get_editor_property('landscape_material')
        mp=m.get_path_name() if m else None
        if m: mats.add(m.get_outer().get_name() if False else m.get_path_name().split('.')[0])
        tl=[]
        try:
            for k,v in a.get_editor_property('target_layers').items():
                li=v.get_editor_property('layer_info_obj') if v else None
                tl.append([str(k), li.get_path_name() if li else None])
        except Exception as e: tl=['ERR '+str(e)]
        out['landscapes'][a.get_actor_label()]={'mat':mp,'layers':tl}
opt=u.AssetRegistryDependencyOptions(include_soft_package_references=True,include_hard_package_references=True,include_searchable_names=False,include_soft_management_references=False,include_hard_management_references=False)
seen=set(); stack=list(mats)
while stack:
    p=stack.pop()
    if p in seen: continue
    seen.add(p)
    d=ar.get_dependencies(p,opt) or []
    d=[str(x) for x in d if str(x).startswith('/Game')]
    out['deps'][p]=d
    stack+=d
kw=['balast','ballast','micir','mıcır','gravel','rail','ray','track','demiryol','crushed','stone','rock','pebble','tas']
fd=u.ARFilter(package_paths=['/Game'],recursive_paths=True)
for ad in ar.get_assets(fd):
    n=str(ad.asset_name); l=n.lower()
    if any(k in l for k in kw):
        out['names'].append([str(ad.package_name), str(ad.asset_class_path.asset_name)])
json.dump(out,open(W+'/k1.json','w'),indent=1,ensure_ascii=False)
print('OK',len(out['landscapes']),len(out['deps']),len(out['names']))
