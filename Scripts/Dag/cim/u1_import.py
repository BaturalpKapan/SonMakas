# Step 2a: import textures + clump FBX meshes into /Game/Cevre/Cim/ and configure them.
import unreal, os
EAL = unreal.EditorAssetLibrary
ROOT = r"C:/Users/TR/Desktop/UnrealProjects/SonMakas/Assetler/Cim"
EXP = ROOT + "/Export"
G = "/Game/Cevre/Cim"
SETS = {"Medium01": "grass_medium_01", "Medium02": "grass_medium_02", "Celandine": "celandine_01"}
MESHES = {"Medium01": ["SM_Cim_Medium01_A", "SM_Cim_Medium01_B", "SM_Cim_Medium01_C"],
          "Medium02": ["SM_Cim_Medium02_A", "SM_Cim_Medium02_B"],
          "Celandine": ["SM_Cim_Celandine_A", "SM_Cim_Celandine_B", "SM_Cim_Celandine_C"]}

tasks = []
def task(src, dest_path, dest_name):
    t = unreal.AssetImportTask()
    t.filename = src
    t.destination_path = dest_path
    t.destination_name = dest_name
    t.automated = True
    t.replace_existing = True
    t.save = False
    tasks.append(t)
    return t

for key, base in SETS.items():
    tx = f"{ROOT}/{base}_2k.blend/textures/{base}_"
    for suf, short in (("diff_2k.jpg", "D"), ("alpha_2k.png", "A"), ("nor_gl_2k.exr", "N"), ("rough_2k.exr", "R")):
        task(tx + suf, G + "/Materials/Textures", f"T_Cim_{key}_{short}")
for key, names in MESHES.items():
    for n in names:
        task(f"{EXP}/{n}.fbx", f"{G}/{key}", n)

unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
for t in tasks:
    print("IMPORTED", os.path.basename(t.filename), list(t.imported_object_paths))
