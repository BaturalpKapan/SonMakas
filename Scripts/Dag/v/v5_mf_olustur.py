# SonMakas - MF_Yuzey_<Set> material function'lari + M_Yuzey_Onizleme (idempotent)
import unreal
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
DIR = '/Game/Cevre/Dag/Yuzeyler'
SETLER = {'DampSand': ('damp_sand', 400), 'ForestFloor': ('forest_floor', 400), 'GrayRocks': ('gray_rocks', 400),
          'Mountainside': ('mountainside', 600), 'RockFace': ('rock_face', 600), 'RockyTrail': ('rocky_trail', 400)}
FIT = unreal.FunctionInputType
def ex(mf, cls, x, y): return MEL.create_material_expression_in_function(mf, cls, x, y)
def con(a, ao, b, bi):
    ok = MEL.connect_material_expressions(a, ao, b, bi)
    if not ok: print('  !! BAGLANTI HATASI', a.get_name(), ao, '->', b.get_name(), bi)
def v4f(p):
    v = unreal.Vector4f()
    for k, val in zip('xyzw', p): v.set_editor_property(k, float(val))
    return v
def finput(mf, name, typ, prev, sort, x, y, desc=''):
    e = ex(mf, unreal.MaterialExpressionFunctionInput, x, y)
    e.set_editor_properties({'input_name': name, 'input_type': typ, 'preview_value': v4f(prev), 'use_preview_value_as_default': True, 'sort_priority': sort, 'description': desc})
    return e
mfs = {}
for setn, (pre, olcek) in SETLER.items():
    path = '%s/MF_Yuzey_%s' % (DIR, setn)
    if EAL.does_asset_exist(path):
        mf = EAL.load_asset(path); MEL.delete_all_material_expressions_in_function(mf)
    else:
        mf = AT.create_asset('MF_Yuzey_%s' % setn, DIR, unreal.MaterialFunction, unreal.MaterialFunctionFactoryNew())
    mf.set_editor_property('expose_to_library', True)
    mf.set_editor_property('library_categories_text', [unreal.Text('SonMakas Yuzey')])
    mf.set_editor_property('description', '%s yuzeyi (diff/nor/rough 4k). UV bagli degilse dunya XY / Olcek (cm basina tekrar) kullanilir.' % setn)
    # dunya UV: AbsoluteWorldPosition.RG / Olcek
    olc = finput(mf, 'Olcek', FIT.FUNCTION_INPUT_SCALAR, (olcek, 0, 0, 0), 0, -1400, -200, 'Bir doku tekrarinin cm cinsinden boyu (dunya UV icin)')
    wp = ex(mf, unreal.MaterialExpressionWorldPosition, -1400, -400)
    msk = ex(mf, unreal.MaterialExpressionComponentMask, -1200, -400); msk.set_editor_properties({'r': True, 'g': True, 'b': False, 'a': False})
    div = ex(mf, unreal.MaterialExpressionDivide, -1000, -300)
    con(wp, '', msk, ''); con(msk, '', div, 'A'); con(olc, '', div, 'B')
    uv = finput(mf, 'UV', FIT.FUNCTION_INPUT_VECTOR2, (0, 0, 0, 0), 1, -800, -300, 'Opsiyonel UV. Bagli degilse dunya XY / Olcek')
    con(div, '', uv, 'Preview')
    renk = finput(mf, 'RenkCarpani', FIT.FUNCTION_INPUT_VECTOR3, (1, 1, 1, 0), 2, -400, -500, 'Diffuse renk carpani')
    pur = finput(mf, 'PuruzlulukCarpani', FIT.FUNCTION_INPUT_SCALAR, (1, 0, 0, 0), 3, -400, 300, 'Roughness carpani')
    ST = unreal.MaterialSamplerType
    def samp(kind, st, y):
        s = ex(mf, unreal.MaterialExpressionTextureSample, -600, y)
        s.set_editor_properties({'texture': EAL.load_asset('/Game/Cevre/%s/%s_%s_4k' % (setn, pre, kind)), 'sampler_type': st,
                                 'sampler_source': unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS})
        con(uv, '', s, 'UVs'); return s
    sd = samp('diff', ST.SAMPLERTYPE_COLOR, -300); sn = samp('nor_gl', ST.SAMPLERTYPE_NORMAL, 0); sr = samp('rough', ST.SAMPLERTYPE_MASKS, 250)
    m1 = ex(mf, unreal.MaterialExpressionMultiply, -250, -350); con(sd, 'RGB', m1, 'A'); con(renk, '', m1, 'B')
    m2 = ex(mf, unreal.MaterialExpressionMultiply, -250, 250); con(sr, 'R', m2, 'A'); con(pur, '', m2, 'B')
    sp = ex(mf, unreal.MaterialExpressionConstant, -250, 450); sp.set_editor_property('r', 0.5)
    mma = ex(mf, unreal.MaterialExpressionMakeMaterialAttributes, 0, 0)
    con(m1, '', mma, 'BaseColor'); con(sn, 'RGB', mma, 'Normal'); con(m2, '', mma, 'Roughness'); con(sp, '', mma, 'Specular')
    out = ex(mf, unreal.MaterialExpressionFunctionOutput, 300, 0); out.set_editor_properties({'output_name': 'Yuzey', 'description': 'MaterialAttributes'})
    con(mma, '', out, '')
    MEL.update_material_function(mf)
    print('MF', path, 'ifade', MEL.get_num_material_expressions_in_function(mf), 'KAYIT', EAL.save_asset(path, False))
    mfs[setn] = mf
# test materyali
tp = DIR + '/M_Yuzey_Onizleme'
mat = EAL.load_asset(tp) if EAL.does_asset_exist(tp) else AT.create_asset('M_Yuzey_Onizleme', DIR, unreal.Material, unreal.MaterialFactoryNew())
MEL.delete_all_material_expressions(mat)
mat.set_editor_property('use_material_attributes', True)
call = MEL.create_material_expression(mat, unreal.MaterialExpressionMaterialFunctionCall, -400, 0)
call.set_material_function(mfs['RockFace'])
print('CALL_OUT', MEL.connect_material_property(call, 'Yuzey', unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES))
MEL.recompile_material(mat)
print('STAT', MEL.get_statistics(mat))
print('KAYIT_MAT', EAL.save_asset(tp, False))
