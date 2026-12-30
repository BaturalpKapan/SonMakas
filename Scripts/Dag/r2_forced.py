import unreal, json
exec(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/f_ortak.py').read())
v = json.load(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/r2_arg.json'))['forced']
for lab, L in LS.items():
    cs = L.get_components_by_class(unreal.LandscapeComponent)
    old = sorted(set(c.get_editor_property('forced_lod') for c in cs))
    for c in cs: c.set_editor_property('forced_lod', v)
    print(lab, 'forced_lod', old, '->', sorted(set(c.get_editor_property('forced_lod') for c in cs)))
