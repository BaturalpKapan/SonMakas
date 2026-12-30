# Headless (editor closed): denser grass meadow + greener GrassMedium ground tint.
# UnrealEditor-Cmd.exe SonMakas.uproject -run=pythonscript -script=<this>
import unreal
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary

# ---- Step 1: LGT density / scale / cull
P = "/Game/Cevre/Cim/LGT_GrassMedium"
lgt = unreal.load_asset(P)
NEW = {"SM_Cim_Medium01": (450.0, 2200, 3500), "SM_Cim_Medium02": (220.0, 2200, 3500), "SM_Cim_Celandine": (25.0, 1800, 2600)}
SC_MIN, SC_MAX = 1.0, 1.4
def pp(cls, v):
    o = cls(); o.set_editor_property("default", v); return o
def iv(a, b):
    o = unreal.FloatInterval(); o.set_editor_property("min", a); o.set_editor_property("max", b); return o
def desc(g):
    return (g.get_editor_property("grass_mesh").get_name(),
            g.get_editor_property("grass_density").get_editor_property("default"),
            g.get_editor_property("start_cull_distance").get_editor_property("default"),
            g.get_editor_property("end_cull_distance").get_editor_property("default"),
            str(g.get_editor_property("scaling")),
            [(round(s.get_editor_property("min"), 2), round(s.get_editor_property("max"), 2)) for s in
             (g.get_editor_property("scale_x"), g.get_editor_property("scale_y"), g.get_editor_property("scale_z"))])
vs = list(lgt.get_editor_property("grass_varieties"))
for g in vs:
    m = g.get_editor_property("grass_mesh").get_name()
    d, sc, ec = NEW[m[:-2]]
    print("OLD", desc(g))
    g.set_editor_property("grass_density", pp(unreal.PerPlatformFloat, d))
    g.set_editor_property("grass_density_quality", pp(unreal.PerQualityLevelFloat, d))
    g.set_editor_property("start_cull_distance", pp(unreal.PerPlatformInt, sc))
    g.set_editor_property("start_cull_distance_quality", pp(unreal.PerQualityLevelInt, sc))
    g.set_editor_property("end_cull_distance", pp(unreal.PerPlatformInt, ec))
    g.set_editor_property("end_cull_distance_quality", pp(unreal.PerQualityLevelInt, ec))
    for k in ("scale_x", "scale_y", "scale_z"):
        g.set_editor_property(k, iv(SC_MIN, SC_MAX))
    try:
        print("  density_range", g.get_editor_property("allowed_density_range"))
    except Exception as e:
        print("  density_range ?", e)
lgt.set_editor_property("grass_varieties", vs)
print("LGT SAVE", EAL.save_asset(P, only_if_is_dirty=False))
for g in lgt.get_editor_property("grass_varieties"):
    print("NEW", desc(g))

# ---- Step 2: greener GrassMedium ground (RenkCarpani)
TINT = (0.70, 1.05, 0.55)
MFP = "/Game/Cevre/Dag/Yuzeyler/MF_Yuzey_GrassMedium"
mf = unreal.load_asset(MFP)
zp = "/Game/Materials/M_IstasyonZemini"
zm = unreal.load_asset(zp)

# Is an explicit RenkCarpani passed from the landscape material?
explicit = []
for e in MEL.get_material_expressions(zm) if hasattr(MEL, "get_material_expressions") else []:
    if isinstance(e, unreal.MaterialExpressionMaterialFunctionCall):
        f = e.get_editor_property("material_function")
        if f and f.get_path_name().split(".")[0] == MFP:
            names = MEL.get_material_expression_input_names(e)
            ins = MEL.get_inputs_for_material_expression(zm, e)
            print("CALL", e.get_name(), list(zip(names, [i.get_name() if i else None for i in ins])))
            for n, i in zip(names, ins):
                if str(n) == "RenkCarpani" and i:
                    explicit.append(i)
print("EXPLICIT RenkCarpani inputs:", [x.get_name() for x in explicit])

v = unreal.Vector4f()
for k, val in zip("xyzw", TINT + (0.0,)):
    v.set_editor_property(k, float(val))
done = False
if explicit:
    for c in explicit:
        if isinstance(c, unreal.MaterialExpressionConstant3Vector):
            print("CONST BEFORE", c.get_editor_property("constant"))
            c.set_editor_property("constant", unreal.LinearColor(TINT[0], TINT[1], TINT[2], 1.0))
            done = True
        else:
            print("!! explicit input is not a Constant3Vector:", c.get_class().get_name())
else:
    for e in MEL.get_material_function_expressions(mf):
        if isinstance(e, unreal.MaterialExpressionFunctionInput) and str(e.get_editor_property("input_name")) == "RenkCarpani":
            print("INPUT BEFORE", e.get_editor_property("preview_value"), "use_preview_as_default", e.get_editor_property("use_preview_value_as_default"))
            e.set_editor_property("preview_value", v)
            e.set_editor_property("use_preview_value_as_default", True)
            print("INPUT AFTER", e.get_editor_property("preview_value"))
            done = True
print("TINT_DONE", done)
if done:
    MEL.update_material_function(mf)   # headless: safe, refreshes dependent materials
    if explicit:
        MEL.recompile_material(zm)     # headless only
    print("MF SAVE", EAL.save_asset(MFP, only_if_is_dirty=False))
    print("ZEMIN SAVE", EAL.save_asset(zp, only_if_is_dirty=False))
print("K4 BITTI")
