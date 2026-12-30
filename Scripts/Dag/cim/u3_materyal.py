# Step 2c: master material M_Cim_Bitki + 3 instances, assign to meshes
import unreal
MEL = unreal.MaterialEditingLibrary
EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
G = "/Game/Cevre/Cim"
MP = unreal.MaterialProperty
TX = G + "/Materials/Textures/T_Cim_"

for key in ("Medium01",):
    for s in "AR":
        t = unreal.load_asset(TX + key + "_" + s)
        print("TEXSIZE", t.get_name(), t.blueprint_get_size_x(), t.blueprint_get_size_y())

path = G + "/Materials/M_Cim_Bitki"
m = unreal.load_asset(path) if EAL.does_asset_exist(path) else \
    AT.create_asset("M_Cim_Bitki", G + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
MEL.delete_all_material_expressions(m)
for _e in list(MEL.get_material_expressions(m)):  # delete_all leaves nodes behind in 5.8
    MEL.delete_material_expression(m, _e)
m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
m.set_editor_property("two_sided", True)
m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
m.set_editor_property("opacity_mask_clip_value", 0.33)
m.set_editor_property("used_with_instanced_static_meshes", True)
SHARED = unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS


def node(cls, x, y):
    return MEL.create_material_expression(m, cls, x, y)


def tex(name, default, stype, x, y):
    e = node(unreal.MaterialExpressionTextureSampleParameter2D, x, y)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("texture", unreal.load_asset(default))
    e.set_editor_property("sampler_type", stype)
    e.set_editor_property("sampler_source", SHARED)
    return e


def scalar(name, v, x, y):
    e = node(unreal.MaterialExpressionScalarParameter, x, y)
    e.set_editor_property("parameter_name", name); e.set_editor_property("default_value", v)
    return e


def vec(name, c, x, y):
    e = node(unreal.MaterialExpressionVectorParameter, x, y)
    e.set_editor_property("parameter_name", name); e.set_editor_property("default_value", unreal.LinearColor(*c))
    return e


C = MEL.connect_material_expressions
ST = unreal.MaterialSamplerType
dif = tex("Diffuse", TX + "Medium01_D", ST.SAMPLERTYPE_COLOR, -900, -400)
alp = tex("Alpha", TX + "Medium01_A", ST.SAMPLERTYPE_LINEAR_GRAYSCALE, -900, 300)
nrm = tex("Normal", TX + "Medium01_N", ST.SAMPLERTYPE_NORMAL, -900, 0)
rgh = tex("Roughness", TX + "Medium01_R", ST.SAMPLERTYPE_MASKS, -900, -100)

# per-instance colour variation: Diffuse * lerp(TintA, TintB, PerInstanceRandom)
pir = node(unreal.MaterialExpressionPerInstanceRandom, -900, -650)
ta = vec("RenkVaryasyonA", (0.88, 0.92, 0.82, 1), -900, -850)
tb = vec("RenkVaryasyonB", (1.10, 1.06, 0.92, 1), -900, -750)
lrp = node(unreal.MaterialExpressionLinearInterpolate, -600, -750)
print(C(ta, "", lrp, "A"), C(tb, "", lrp, "B"), C(pir, "", lrp, "Alpha"))
mul = node(unreal.MaterialExpressionMultiply, -400, -500)
print(C(dif, "RGB", mul, "A"), C(lrp, "", mul, "B"))
print("BC", MEL.connect_material_property(mul, "", MP.MP_BASE_COLOR))
ssg = scalar("SubsurfaceGucu", 0.5, -600, -300)
ssm = node(unreal.MaterialExpressionMultiply, -300, -300)
print(C(mul, "", ssm, "A"), C(ssg, "", ssm, "B"))
print("SSS", MEL.connect_material_property(ssm, "", MP.MP_SUBSURFACE_COLOR))
print("R", MEL.connect_material_property(rgh, "R", MP.MP_ROUGHNESS))
print("N", MEL.connect_material_property(nrm, "RGB", MP.MP_NORMAL))
print("OM", MEL.connect_material_property(alp, "R", MP.MP_OPACITY_MASK))

# wind: SimpleGrassWind, weight = saturate(local Z / RuzgarYukseklik) so the base stays put
wf = node(unreal.MaterialExpressionMaterialFunctionCall, -300, 400)
wf.set_editor_property("material_function", unreal.load_asset(
    "/Engine/Functions/Engine_MaterialFunctions01/WorldPositionOffset/SimpleGrassWind"))
MEL.update_material_function(wf.get_editor_property("material_function"), None) if False else None
lp = node(unreal.MaterialExpressionLocalPosition, -1100, 600)
mk = node(unreal.MaterialExpressionComponentMask, -900, 600)
mk.set_editor_property("r", False); mk.set_editor_property("g", False); mk.set_editor_property("b", True); mk.set_editor_property("a", False)
hz = scalar("RuzgarYukseklik", 35.0, -900, 700)
dv = node(unreal.MaterialExpressionDivide, -700, 600)
sat = node(unreal.MaterialExpressionSaturate, -550, 600)
print(C(lp, "", mk, ""), C(mk, "", dv, "A"), C(hz, "", dv, "B"), C(dv, "", sat, ""))
wi = scalar("RuzgarSiddeti", 0.3, -550, 350)
ws = scalar("RuzgarHizi", 0.5, -550, 450)
print("WINDIN", MEL.get_material_expression_input_names(wf))
print(C(wi, "", wf, "WindIntensity"), C(sat, "", wf, "WindWeight"), C(ws, "", wf, "WindSpeed"))
awpo = node(unreal.MaterialExpressionConstant3Vector, -550, 550)
print("AWPO", C(awpo, "", wf, "AdditionalWPO"))
print("WPO", MEL.connect_material_property(wf, "", MP.MP_WORLD_POSITION_OFFSET))
MEL.layout_material_expressions(m)
MEL.recompile_material(m)
print("SAVE M", EAL.save_asset(path, only_if_is_dirty=False))
print("STATS", MEL.get_statistics(m))

# instances
for key in ("Medium01", "Medium02", "Celandine"):
    ip = f"{G}/Materials/MI_Cim_{key}"
    mi = unreal.load_asset(ip) if EAL.does_asset_exist(ip) else \
        AT.create_asset(f"MI_Cim_{key}", G + "/Materials", unreal.MaterialInstanceConstant,
                        unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, m)
    for pn, s in (("Diffuse", "D"), ("Alpha", "A"), ("Normal", "N"), ("Roughness", "R")):
        MEL.set_material_instance_texture_parameter_value(mi, pn, unreal.load_asset(f"{TX}{key}_{s}"))
    if key == "Celandine":
        MEL.set_material_instance_scalar_parameter_value(mi, "RuzgarYukseklik", 18.0)
    MEL.update_material_instance(mi)
    print("SAVE MI", EAL.save_asset(ip, only_if_is_dirty=False))
    for p in EAL.list_assets(f"{G}/{key}", recursive=False):
        a = unreal.load_asset(p)
        if isinstance(a, unreal.StaticMesh):
            a.set_material(0, mi)
            print("ASSIGN", a.get_name(), mi.get_name())
