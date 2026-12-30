import unreal
EAL = unreal.EditorAssetLibrary
for s in ['DampSand','ForestFloor','GrayRocks','Mountainside','RockFace','RockyTrail']:
    for a in EAL.list_assets('/Game/Cevre/'+s, recursive=True, include_folder=False):
        o = EAL.load_asset(a)
        if isinstance(o, unreal.Texture2D):
            print(s, a.split('.')[0], o.get_editor_property('compression_settings'), 'srgb', o.get_editor_property('srgb'), 'flip', o.get_editor_property('flip_green_channel'), o.blueprint_get_size_x())
        else: print(s, a, type(o).__name__)
print('MF_DIR', EAL.does_directory_exist('/Game/Cevre/Dag/Yuzeyler'))
