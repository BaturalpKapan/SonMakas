# cim5: shorter (LockXY, low Z) and denser grass; only edits the LandscapeGrassType asset (open editor)
# UnrealEditor-Cmd.exe SonMakas.uproject -run=pythonscript -script=<this>
import unreal
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary

# ---- Step 1: LGT density / scale / cull
P = "/Game/Cevre/Cim/LGT_GrassMedium"
lgt = unreal.load_asset(P)
import json; _a = json.load(open(r"C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/cim5/lgt_arg.json")); D1, D2, D3 = _a["d"]
NEW = {"SM_Cim_Medium01": (D1, 1700, 2700), "SM_Cim_Medium02": (D2, 1700, 2700), "SM_Cim_Celandine": (D3, 1400, 2100)}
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
    g.set_editor_property("scaling", unreal.GrassScaling.LOCK_XY)
    zr = (0.7, 0.9) if "Celandine" in m else (0.45, 0.65)
    g.set_editor_property("scale_x", iv(0.9, 1.15)); g.set_editor_property("scale_y", iv(0.9, 1.15))
    g.set_editor_property("scale_z", iv(*zr))
    try:
        print("  density_range", g.get_editor_property("allowed_density_range"))
    except Exception as e:
        print("  density_range ?", e)
lgt.set_editor_property("grass_varieties", vs)
print("LGT SAVE", EAL.save_asset(P, only_if_is_dirty=False))
for g in lgt.get_editor_property("grass_varieties"):
    print("NEW", desc(g))

