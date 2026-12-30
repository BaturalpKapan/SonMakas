import unreal
MEL = unreal.MaterialEditingLibrary
EAL = unreal.EditorAssetLibrary
TCS = unreal.TextureCompressionSettings
D = '/Game/Cevre/Dag/Yuzeyler/'
SRC = D + 'MF_Yuzey_DampSand'
FAB = '/Game/Fab/Megascans/Surfaces/'
SETS = [
 ('MF_Yuzey_Boulder01', '/Game/Cevre/Boulder01/boulder_01_diff_4k', '/Game/Cevre/Boulder01/boulder_01_nor_gl_4k', '/Game/Cevre/Boulder01/boulder_01_rough_4k', False),
 ('MF_Yuzey_RockMoss', '/Game/Cevre/RockMossSet/rock_moss_set_02_diff_4k', '/Game/Cevre/RockMossSet/rock_moss_set_02_nor_gl_4k', '/Game/Cevre/RockMossSet/rock_moss_set_02_rough_4k', False),
 ('MF_Yuzey_GrassMedium', '/Game/Cevre/GrassMedium01/grass_medium_01_diff_4k', '/Game/Cevre/GrassMedium01/grass_medium_01_nor_gl_4k', '/Game/Cevre/GrassMedium01/grass_medium_01_rough_4k', False),
 ('MF_Yuzey_GravelOnSoil', FAB+'Gravel_on_Soil_rmrkzip0/High/rmrkzip0_tier_1/Textures/T_rmrkzip0_4K_B', FAB+'Gravel_on_Soil_rmrkzip0/High/rmrkzip0_tier_1/Textures/T_rmrkzip0_4K_N', FAB+'Gravel_on_Soil_rmrkzip0/High/rmrkzip0_tier_1/Textures/T_rmrkzip0_4K_ORM', True),
 ('MF_Yuzey_Snow', FAB+'Snow_qbArR0/High/qbArR0_tier_1/Textures/T_qbArR0_4K_B', FAB+'Snow_qbArR0/High/qbArR0_tier_1/Textures/T_qbArR0_4K_N', FAB+'Snow_qbArR0/High/qbArR0_tier_1/Textures/T_qbArR0_4K_ORM', True),
]
def fix(path, kind, gl):
    t = unreal.load_asset(path); ch = []
    cs, srgb, fg = t.get_editor_property('compression_settings'), t.get_editor_property('srgb'), t.get_editor_property('flip_green_channel')
    if kind == 'diff':
        if cs != TCS.TC_DEFAULT: ch.append(('compression_settings', TCS.TC_DEFAULT))
        if not srgb: ch.append(('srgb', True))
    elif kind == 'nor':
        if cs != TCS.TC_NORMALMAP: ch.append(('compression_settings', TCS.TC_NORMALMAP))
        if srgb: ch.append(('srgb', False))
        if gl and not fg: ch.append(('flip_green_channel', True))
    else:
        if cs != TCS.TC_MASKS: ch.append(('compression_settings', TCS.TC_MASKS))
        if srgb: ch.append(('srgb', False))
    for k, v in ch:
        t.set_editor_property(k, v)
    if ch:
        t.post_edit_change() if hasattr(t, 'post_edit_change') else None
        print('TEXFIX', path, [(k, str(v)) for k, v in ch], 'was', cs, srgb, fg, 'save', EAL.save_asset(path, only_if_is_dirty=False))
    else:
        print('TEXOK', path, cs, srgb, fg)
    return t
for name, dp, np_, rp, fab in SETS:
    dt = fix(dp, 'diff', False); nt = fix(np_, 'nor', not fab); rt = fix(rp, 'rough', False)
    p = D + name
    if EAL.does_asset_exist(p):
        print('EXISTS', p); mf = unreal.load_asset(p)
    else:
        mf = EAL.duplicate_asset(SRC, p)
    ex = {e.get_name(): e for e in MEL.get_material_function_expressions(mf)}
    ex['MaterialExpressionTextureSample_0'].set_editor_property('texture', dt)
    ex['MaterialExpressionTextureSample_1'].set_editor_property('texture', nt)
    ex['MaterialExpressionTextureSample_2'].set_editor_property('texture', rt)
    for k in ['MaterialExpressionTextureSample_0','MaterialExpressionTextureSample_1','MaterialExpressionTextureSample_2']:
        ex[k].set_editor_property('sampler_source', unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
    short = name.replace('MF_Yuzey_', '')
    if fab:
        print('ROUGH<-G', MEL.connect_material_expressions(ex['MaterialExpressionTextureSample_2'], 'G', ex['MaterialExpressionMultiply_1'], 'A'))
        print('AO<-R', MEL.connect_material_expressions(ex['MaterialExpressionTextureSample_2'], 'R', ex['MaterialExpressionMakeMaterialAttributes_0'], 'AmbientOcclusion'))
        mf.set_editor_property('description', '%s yuzeyi (Fab Megascans B/N/ORM 4k; ORM: R=AO, G=Roughness). UV bagli degilse dunya XY / Olcek (cm basina tekrar) kullanilir.' % short)
    else:
        mf.set_editor_property('description', '%s yuzeyi (diff/nor/rough 4k). UV bagli degilse dunya XY / Olcek (cm basina tekrar) kullanilir.' % short)
    MEL.update_material_function(mf)
    print('MF', p, 'save', EAL.save_asset(p, only_if_is_dirty=False))
    for e in MEL.get_material_function_expressions(mf):
        if isinstance(e, unreal.MaterialExpressionTextureSample):
            print('   ', e.get_name(), e.get_editor_property('texture').get_path_name(), e.get_editor_property('sampler_source'), e.get_editor_property('sampler_type'))
