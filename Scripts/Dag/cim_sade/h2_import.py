# Import 6 GLB clumps via Interchange (automated), then: nanite off, no collision, keep normals. Report materials.
import unreal, os
OUT = "C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/cim_sade/h2_out.txt"
f = open(OUT, "w")
def P(*a):
    s = " ".join(str(x) for x in a); f.write(s + "\n"); f.flush(); print(s)
SRC = "C:/Users/TR/Desktop/UnrealProjects/SonMakas/Assetler/CimSade/"
DST = "/Game/Cevre/Cim/Sade"
EAL = unreal.EditorAssetLibrary
NAMES = ["SM_CimSade_A","SM_CimSade_B","SM_CimSade_C","SM_CimSade_Kuru","SM_CimSade_CicekS","SM_CimSade_CicekB"]
tasks = []
for n in NAMES:
    t = unreal.AssetImportTask()
    t.filename = SRC + n + ".glb"; t.destination_path = DST
    t.automated = True; t.save = False; t.replace_existing = True
    tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
for t in tasks: P("IMPORTED", t.filename, list(t.imported_object_paths))
P("ASSETS", EAL.list_assets(DST, recursive=True))
