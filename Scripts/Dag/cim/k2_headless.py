# Headless (editor closed): grass density x4 + tighter cull + earlier LODs; MF_Yuzey_GrassMedium -> LeafyGrass textures.
# UnrealEditor-Cmd.exe SonMakas.uproject -run=pythonscript -script=<this>
import unreal
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
TCS = unreal.TextureCompressionSettings
G = "/Game/Cevre/Cim"

# ---- Step 1: LGT density / cull
P = G + "/LGT_GrassMedium"
lgt = unreal.load_asset(P)
NEW = {"SM_Cim_Medium01": (240.0, 2500, 4000), "SM_Cim_Medium02": (120.0, 2500, 4000), "SM_Cim_Celandine": (20.0, 2000, 3000)}
def pp(cls, v):
    o = cls(); o.set_editor_property("default", v); return o
vs = list(lgt.get_editor_property("grass_varieties"))
for g in vs:
    m = g.get_editor_property("grass_mesh").get_name()
    d, sc, ec = NEW[m[:-2]]
    print("OLD", m, g.get_editor_property("grass_density").get_editor_property("default"),
          g.get_editor_property("start_cull_distance").get_editor_property("default"),
          g.get_editor_property("end_cull_distance").get_editor_property("default"))
    g.set_editor_property("grass_density", pp(unreal.PerPlatformFloat, d))
    g.set_editor_property("grass_density_quality", pp(unreal.PerQualityLevelFloat, d))
    g.set_editor_property("start_cull_distance", pp(unreal.PerPlatformInt, sc))
    g.set_editor_property("start_cull_distance_quality", pp(unreal.PerQualityLevelInt, sc))
    g.set_editor_property("end_cull_distance", pp(unreal.PerPlatformInt, ec))
    g.set_editor_property("end_cull_distance_quality", pp(unreal.PerQualityLevelInt, ec))
lgt.set_editor_property("grass_varieties", vs)
print("LGT SAVE", EAL.save_asset(P, only_if_is_dirty=False))
for g in lgt.get_editor_property("grass_varieties"):
    print("NEW", g.get_editor_property("grass_mesh").get_name(),
          g.get_editor_property("grass_density").get_editor_property("default"),
          g.get_editor_property("start_cull_distance").get_editor_property("default"),
          g.get_editor_property("end_cull_distance").get_editor_property("default"))

# ---- Step 1b: earlier LODs (same reduction %, screen sizes 1.0/0.25/0.1)
SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem) or unreal.new_object(unreal.StaticMeshEditorSubsystem)
for p in EAL.list_assets(G, recursive=True):
    sm = unreal.load_asset(p)
    if not isinstance(sm, unreal.StaticMesh):
        continue
    opts = unreal.StaticMeshReductionOptions()
    opts.auto_compute_lod_screen_size = False
    rs = []
    for pct, scr in ((1.0, 1.0), (0.5, 0.25), (0.25, 0.1)):
        s = unreal.StaticMeshReductionSettings(); s.percent_triangles = pct; s.screen_size = scr; rs.append(s)
    opts.reduction_settings = rs
    n = SMS.set_lods(sm, opts)
    print("LOD", sm.get_name(), n, "tris", [SMS.get_number_verts(sm, i) for i in range(SMS.get_lod_count(sm))],
          "screen", list(SMS.get_lod_screen_sizes(sm)) if hasattr(SMS, "get_lod_screen_sizes") else "?",
          "mat", sm.get_material(0).get_name(), "save", EAL.save_asset(p, only_if_is_dirty=False))

# ---- Step 2: MF_Yuzey_GrassMedium -> LeafyGrass
def fix(path, kind):
    t = unreal.load_asset(path); ch = []
    cs, srgb, fg = t.get_editor_property('compression_settings'), t.get_editor_property('srgb'), t.get_editor_property('flip_green_channel')
    if kind == 'diff':
        if cs != TCS.TC_DEFAULT: ch.append(('compression_settings', TCS.TC_DEFAULT))
        if not srgb: ch.append(('srgb', True))
    elif kind == 'nor':
        if cs != TCS.TC_NORMALMAP: ch.append(('compression_settings', TCS.TC_NORMALMAP))
        if srgb: ch.append(('srgb', False))
        if not fg: ch.append(('flip_green_channel', True))
    else:
        if cs != TCS.TC_MASKS: ch.append(('compression_settings', TCS.TC_MASKS))
        if srgb: ch.append(('srgb', False))
    for k, v in ch:
        t.set_editor_property(k, v)
    if ch:
        print('TEXFIX', path, [(k, str(v)) for k, v in ch], 'was', cs, srgb, fg, 'save', EAL.save_asset(path, only_if_is_dirty=False))
    else:
        print('TEXOK', path, cs, srgb, fg)
    return t
L = "/Game/Cevre/LeafyGrass/"
dt, nt, rt = fix(L + "leafy_grass_diff_4k", "diff"), fix(L + "leafy_grass_nor_gl_4k", "nor"), fix(L + "leafy_grass_rough_4k", "rough")
# reference: GrassMedium01 normal flags, for comparison
o = unreal.load_asset("/Game/Cevre/GrassMedium01/grass_medium_01_nor_gl_4k")
print("REF grass_medium nor", o.get_editor_property('compression_settings'), o.get_editor_property('srgb'), o.get_editor_property('flip_green_channel'))
MFP = "/Game/Cevre/Dag/Yuzeyler/MF_Yuzey_GrassMedium"
mf = unreal.load_asset(MFP)
ex = {e.get_name(): e for e in MEL.get_material_function_expressions(mf)}
for k in sorted(ex):
    if isinstance(ex[k], unreal.MaterialExpressionTextureSample):
        print("BEFORE", k, ex[k].get_editor_property('texture').get_path_name(), ex[k].get_editor_property('sampler_type'))
for k, t in (('MaterialExpressionTextureSample_0', dt), ('MaterialExpressionTextureSample_1', nt), ('MaterialExpressionTextureSample_2', rt)):
    ex[k].set_editor_property('texture', t)
mf.set_editor_property('description', 'GrassMedium yuzeyi (LeafyGrass diff/nor/rough 4k). UV bagli degilse dunya XY / Olcek (cm basina tekrar) kullanilir.')
MEL.update_material_function(mf)   # headless: safe, refreshes dependent materials
print("MF SAVE", EAL.save_asset(MFP, only_if_is_dirty=False))
for e in MEL.get_material_function_expressions(mf):
    if isinstance(e, unreal.MaterialExpressionTextureSample):
        print("AFTER", e.get_name(), e.get_editor_property('texture').get_path_name(), e.get_editor_property('sampler_type'))
zp = "/Game/Materials/M_IstasyonZemini"
print("ZEMIN dirty-save", EAL.save_asset(zp, only_if_is_dirty=True))
print("K2 BITTI")
