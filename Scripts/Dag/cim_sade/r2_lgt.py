# cim_sade (open editor): replace LGT_GrassMedium varieties with 6 SM_CimSade_* entries, everything else copied from current variety 0.
import unreal
f = open("C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/cim_sade/r2_out.txt","w")
def P(*a):
    s=" ".join(str(x) for x in a); f.write(s+"\n"); f.flush(); print(s)
les = unreal.LevelEditorSubsystem()
if les.is_in_play_in_editor():
    P("PIE ACIK - DURDU (once PIE kapat)"); raise SystemExit
EAL = unreal.EditorAssetLibrary
P_ = "/Game/Cevre/Cim/LGT_GrassMedium"
assert EAL.does_asset_exist("/Game/Cevre/Cim/LGT_GrassMedium_EskiYedek")
NEW = [("SM_CimSade_A",160),("SM_CimSade_B",120),("SM_CimSade_C",100),("SM_CimSade_Kuru",20),("SM_CimSade_CicekS",8),("SM_CimSade_CicekB",8)]
lgt = unreal.load_asset(P_)
old = list(lgt.get_editor_property("grass_varieties"))
for g in old: P("OLD", g.get_editor_property("grass_mesh").get_name(), g.get_editor_property("grass_density").get_editor_property("default"))
v0 = old[0]
def pp(cls, v):
    o = cls(); o.set_editor_property("default", v); return o
new = []
for mesh, d in NEW:
    g = v0.copy()
    g.set_editor_property("grass_mesh", unreal.load_asset("/Game/Cevre/Cim/Sade/" + mesh))
    g.set_editor_property("grass_density", pp(unreal.PerPlatformFloat, float(d)))
    g.set_editor_property("grass_density_quality", pp(unreal.PerQualityLevelFloat, float(d)))
    g.set_editor_property("scaling", unreal.GrassScaling.UNIFORM)
    for k in ("scale_x","scale_y","scale_z"):
        g.set_editor_property(k, unreal.FloatInterval(0.85, 1.20))
    new.append(g)
lgt.set_editor_property("grass_varieties", new)
P("SAVE", EAL.save_asset(P_, only_if_is_dirty=False))
def q(o):
    try: return o.get_editor_property("default")
    except Exception: return o
for g in unreal.load_asset(P_).get_editor_property("grass_varieties"):
    sx = g.get_editor_property("scale_x")
    P("NEW", g.get_editor_property("grass_mesh").get_name(), "dens", q(g.get_editor_property("grass_density")), "densQ", q(g.get_editor_property("grass_density_quality")),
      "scale", g.get_editor_property("scaling"), sx.min, sx.max,
      "cull", q(g.get_editor_property("start_cull_distance")), q(g.get_editor_property("end_cull_distance")),
      "cullQ", q(g.get_editor_property("start_cull_distance_quality")), q(g.get_editor_property("end_cull_distance_quality")),
      "shadow dyn/contact", g.get_editor_property("cast_dynamic_shadow"), g.get_editor_property("cast_contact_shadow"),
      "minLOD", g.get_editor_property("min_lod"), "grid", g.get_editor_property("use_grid"), "jitter", g.get_editor_property("placement_jitter"),
      "align", g.get_editor_property("align_to_surface"), "randrot", g.get_editor_property("random_rotation"),
      "decals", g.get_editor_property("receives_decals"), "lmap", g.get_editor_property("use_landscape_lightmap"))
unreal.SystemLibrary.execute_console_command(None, "grass.FlushCache")
P("FLUSH done; R2 BITTI")
