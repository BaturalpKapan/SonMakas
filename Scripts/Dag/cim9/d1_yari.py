# cim9: halve grass density only (open editor). Cull / scale untouched.
import unreal
EAL = unreal.EditorAssetLibrary
P = "/Game/Cevre/Cim/LGT_GrassMedium"
NEW = {"SM_Cim_Medium01": 350, "SM_Cim_Medium02": 160, "SM_Cim_Celandine": 15}
lgt = unreal.load_asset(P)

def pp(cls, v):
    o = cls(); o.set_editor_property("default", v); return o

def desc(g):
    def q(name):
        o = g.get_editor_property(name)
        try:
            return (o.get_editor_property("default"), str(o.get_editor_property("per_quality")))
        except Exception:
            return o.get_editor_property("default")
    return (g.get_editor_property("grass_mesh").get_name(),
            "dens", g.get_editor_property("grass_density").get_editor_property("default"), q("grass_density_quality"),
            "cull", g.get_editor_property("start_cull_distance").get_editor_property("default"),
            g.get_editor_property("end_cull_distance").get_editor_property("default"),
            "cullQ", q("start_cull_distance_quality"), q("end_cull_distance_quality"))

vs = list(lgt.get_editor_property("grass_varieties"))
for g in vs:
    m = g.get_editor_property("grass_mesh").get_name()
    d = NEW[m[:-2]]
    print("OLD", desc(g))
    g.set_editor_property("grass_density", pp(unreal.PerPlatformFloat, d))
    g.set_editor_property("grass_density_quality", pp(unreal.PerQualityLevelFloat, d))
lgt.set_editor_property("grass_varieties", vs)
print("LGT SAVE", EAL.save_asset(P, only_if_is_dirty=False))
for g in lgt.get_editor_property("grass_varieties"):
    print("NEW", desc(g))
unreal.SystemLibrary.execute_console_command(unreal.EditorLevelLibrary.get_editor_world(), "grass.FlushCache")
print("FLUSH DONE")
