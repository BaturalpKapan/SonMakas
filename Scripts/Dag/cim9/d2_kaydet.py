import unreal
P = "/Game/Cevre/Cim/LGT_GrassMedium"
lgt = unreal.load_asset(P)
print("DENS", [g.get_editor_property("grass_density").get_editor_property("default") for g in lgt.get_editor_property("grass_varieties")])
print("LGT SAVE", unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
unreal.SystemLibrary.execute_console_command(None, "grass.FlushCache")
print("FLUSH SENT")
