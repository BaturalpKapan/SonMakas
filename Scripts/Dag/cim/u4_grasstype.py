# Step 3: LGT_GrassMedium
import unreal
EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
G = "/Game/Cevre/Cim"
P = G + "/LGT_GrassMedium"
lgt = unreal.load_asset(P) if EAL.does_asset_exist(P) else \
    AT.create_asset("LGT_GrassMedium", G, unreal.LandscapeGrassType, None)
print("LGT", lgt)

D01 = 60.0
SPEC = [("Medium01/SM_Cim_Medium01_" + v, D01, 4000, 6000) for v in "ABC"] + \
       [("Medium02/SM_Cim_Medium02_" + v, D01 / 2, 4000, 6000) for v in "AB"] + \
       [("Celandine/SM_Cim_Celandine_" + v, D01 / 10, 2500, 3500) for v in "ABC"]


def pp(cls, v):
    o = cls(); o.set_editor_property("default", v); return o


vs = []
for mesh, dens, sc, ec in SPEC:
    g = unreal.GrassVariety()
    g.set_editor_property("grass_mesh", unreal.load_asset(f"{G}/{mesh}"))
    g.set_editor_property("grass_density", pp(unreal.PerPlatformFloat, dens))
    g.set_editor_property("grass_density_quality", pp(unreal.PerQualityLevelFloat, dens))
    g.set_editor_property("use_grid", False)
    g.set_editor_property("start_cull_distance", pp(unreal.PerPlatformInt, sc))
    g.set_editor_property("start_cull_distance_quality", pp(unreal.PerQualityLevelInt, sc))
    g.set_editor_property("end_cull_distance", pp(unreal.PerPlatformInt, ec))
    g.set_editor_property("end_cull_distance_quality", pp(unreal.PerQualityLevelInt, ec))
    g.set_editor_property("scaling", unreal.GrassScaling.UNIFORM)
    g.set_editor_property("scale_x", unreal.FloatInterval(0.8, 1.2))
    g.set_editor_property("random_rotation", True)
    g.set_editor_property("align_to_surface", True)
    g.set_editor_property("cast_dynamic_shadow", False)
    g.set_editor_property("cast_contact_shadow", False)
    g.set_editor_property("receives_decals", False)
    g.set_editor_property("weight_attenuates_max_scale", False)
    g.set_editor_property("allowed_density_range", unreal.FloatInterval(0.0, 1.0))
    vs.append(g)
lgt.set_editor_property("grass_varieties", vs)
print("SAVE", EAL.save_asset(P, only_if_is_dirty=False))
for g in lgt.get_editor_property("grass_varieties"):
    print("V", g.get_editor_property("grass_mesh").get_name(),
          g.get_editor_property("grass_density").get_editor_property("default"),
          g.get_editor_property("start_cull_distance").get_editor_property("default"),
          g.get_editor_property("end_cull_distance").get_editor_property("default"),
          g.get_editor_property("scale_x"), g.get_editor_property("align_to_surface"),
          g.get_editor_property("cast_dynamic_shadow"), g.get_editor_property("allowed_density_range"))
print("density scaling flag", lgt.get_editor_property("enable_density_scaling"))
