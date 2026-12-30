# Headless driver (editor crashed): re-run import/settings/material/grass type/landscape material, then save.
# UnrealEditor-Cmd.exe SonMakas.uproject -run=pythonscript -script=<this>
import unreal, runpy
D = "C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/cim/"
for f in ("u1_import.py", "u2_ayar.py", "u3_materyal.py", "u4_grasstype.py", "u5_zemin_grass.py"):
    print("=== RUN", f)
    try:
        runpy.run_path(D + f, run_name="__main__")
    except SystemExit as e:
        print("SYSTEMEXIT", f, e)
EAL = unreal.EditorAssetLibrary
for p in EAL.list_assets("/Game/Cevre/Cim", recursive=True):
    n = p.split("/")[-1].split(".")[0]
    if n.startswith(("SM_", "T_", "M_", "MI_", "LGT_")):
        print("SAVEASSET", n, EAL.save_asset(p, only_if_is_dirty=False))
    else:
        print("SKIP (placeholder, not saved)", p)
m = unreal.load_asset("/Game/Materials/M_IstasyonZemini")
print("ZEMIN STATS", unreal.MaterialEditingLibrary.get_statistics(m))
print("HEPSI BITTI")
