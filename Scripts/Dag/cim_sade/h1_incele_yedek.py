import unreal
EAL = unreal.EditorAssetLibrary
P = "/Game/Cevre/Cim/LGT_GrassMedium"; BK = "/Game/Cevre/Cim/LGT_GrassMedium_EskiYedek"
lgt = unreal.load_asset(P)
vs = list(lgt.get_editor_property("grass_varieties"))
print("N", len(vs))
g = vs[0]
print("DIR", [n for n in dir(g) if not n.startswith("_")])
def show(v):
    for k in ("default","per_quality","per_platform"):
        pass
    try:
        return "default=%s perQ=%s" % (v.get_editor_property("default"), v.get_editor_property("per_quality"))
    except Exception:
        try: return "default=%s perP=%s" % (v.get_editor_property("default"), v.get_editor_property("per_platform"))
        except Exception: return str(v)
for i,gv in enumerate(vs):
    print("=== VARIETY", i)
    for n in [x for x in dir(gv) if not x.startswith("_") and not callable(getattr(gv,x,None))]:
        try: print("  ", n, "=", show(gv.get_editor_property(n)))
        except Exception as e: print("  ", n, "ERR", e)
if EAL.does_asset_exist(BK): print("BACKUP EXISTS ALREADY")
else:
    r = EAL.duplicate_asset(P, BK); print("DUP", r)
    print("SAVE BK", EAL.save_asset(BK, only_if_is_dirty=False))
print("H1 BITTI")
