import unreal
EAL = unreal.EditorAssetLibrary
for s in ['DampSand','ForestFloor','GrayRocks','Mountainside','RockFace','RockyTrail']:
    for a in EAL.list_assets('/Game/Cevre/'+s, recursive=True, include_folder=False):
        p = a.split('.')[0]; n = p.split('/')[-1]; t = EAL.load_asset(p)
        if not isinstance(t, unreal.Texture2D): continue
        if '_nor_gl_' in n:
            t.set_editor_properties({'compression_settings': unreal.TextureCompressionSettings.TC_NORMALMAP, 'srgb': False, 'flip_green_channel': True})
        elif '_rough_' in n:
            t.set_editor_properties({'compression_settings': unreal.TextureCompressionSettings.TC_MASKS, 'srgb': False})
        elif '_diff_' in n:
            t.set_editor_properties({'compression_settings': unreal.TextureCompressionSettings.TC_DEFAULT, 'srgb': True})
        else: continue
        print('AYAR', n, t.get_editor_property('compression_settings'), t.get_editor_property('srgb'), t.get_editor_property('flip_green_channel'), 'KAYIT', EAL.save_asset(p, False))
