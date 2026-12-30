import unreal
exec(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/f_ortak.py').read())
for lab, L in LS.items():
    old = L.get_editor_property('lod_group_key')
    L.set_editor_property('lod_group_key', 7)
    print(lab, 'lod_group_key', old, '->', L.get_editor_property('lod_group_key'))
