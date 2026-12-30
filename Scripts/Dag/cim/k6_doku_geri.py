# Headless (editor closed): revert MF_Yuzey_GrassMedium to grass_medium_01 textures and RenkCarpani (1,1,1).
# UnrealEditor-Cmd.exe SonMakas.uproject -run=pythonscript -script=<this>
import unreal
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary

G = "/Game/Cevre/GrassMedium01/"
TEX = {"MaterialExpressionTextureSample_0": G + "grass_medium_01_diff_4k",
       "MaterialExpressionTextureSample_1": G + "grass_medium_01_nor_gl_4k",
       "MaterialExpressionTextureSample_2": G + "grass_medium_01_rough_4k"}
MFP = "/Game/Cevre/Dag/Yuzeyler/MF_Yuzey_GrassMedium"
mf = unreal.load_asset(MFP)
ex = {e.get_name(): e for e in MEL.get_material_function_expressions(mf)}

ok = True
for k, p in TEX.items():
    t = unreal.load_asset(p)
    if not t or k not in ex:
        print("!! missing", k, p); ok = False; continue
    print("BEFORE", k, ex[k].get_editor_property("texture").get_path_name())
    ex[k].set_editor_property("texture", t)

v = unreal.Vector4f()
for c in "xyzw":
    v.set_editor_property(c, 1.0 if c != "w" else 0.0)
tint_ok = False
for e in ex.values():
    if isinstance(e, unreal.MaterialExpressionFunctionInput) and str(e.get_editor_property("input_name")) == "RenkCarpani":
        pv = e.get_editor_property("preview_value")
        print("TINT BEFORE", [round(pv.get_editor_property(c), 3) for c in "xyzw"])
        e.set_editor_property("preview_value", v)
        tint_ok = True
print("TINT FOUND", tint_ok)

mf.set_editor_property("description", "GrassMedium yuzeyi (grass_medium_01 diff/nor/rough 4k). UV bagli degilse dunya XY / Olcek (cm basina tekrar) kullanilir.")
if ok and tint_ok:
    MEL.update_material_function(mf)   # headless: refreshes M_IstasyonZemini
    print("MF SAVE", EAL.save_asset(MFP, only_if_is_dirty=False))
    zp = "/Game/Materials/M_IstasyonZemini"
    print("ZEMIN SAVE", EAL.save_asset(zp, only_if_is_dirty=False))

# ---- read back
mf2 = unreal.load_asset(MFP)
for e in MEL.get_material_function_expressions(mf2):
    if isinstance(e, unreal.MaterialExpressionTextureSample):
        print("AFTER", e.get_name(), e.get_editor_property("texture").get_path_name())
    if isinstance(e, unreal.MaterialExpressionFunctionInput) and str(e.get_editor_property("input_name")) == "RenkCarpani":
        pv = e.get_editor_property("preview_value")
        print("TINT AFTER", [round(pv.get_editor_property(c), 3) for c in "xyzw"], "use_preview_as_default", e.get_editor_property("use_preview_value_as_default"))
print("K6 BITTI")
