# READ-ONLY: export source art of each albedo (AssetExportTask) to scratch, for full-res previews
import unreal as u
D='C:/Users/TR/AppData/Local/Temp/claude/s/839603687235/scratchpad/kaynak/'
T={'Yamac':'/Game/Cevre/Mountainside/mountainside_diff_4k','Kaya':'/Game/Cevre/RockFace/rock_face_diff_4k',
'DampSand':'/Game/Cevre/DampSand/damp_sand_diff_4k','ForestFloor':'/Game/Cevre/ForestFloor/forest_floor_diff_4k',
'GrayRocks':'/Game/Cevre/GrayRocks/gray_rocks_diff_4k','RockyTrail':'/Game/Cevre/RockyTrail/rocky_trail_diff_4k',
'BrownMud':'/Game/Cevre/BrownMud/brown_mud_diff_4k','FarmSoil':'/Game/Cevre/FarmSoil/farm_soil_diff_4k',
'LeafyGrass':'/Game/Cevre/LeafyGrass/leafy_grass_diff_4k','Boulder':'/Game/Cevre/Boulder01/boulder_01_diff_4k',
'RockMoss':'/Game/Cevre/RockMossSet/rock_moss_set_02_diff_4k',
'GravelOnSoil':'/Game/Fab/Megascans/Surfaces/Gravel_on_Soil_rmrkzip0/High/rmrkzip0_tier_1/Textures/T_rmrkzip0_4K_B',
'Snow':'/Game/Fab/Megascans/Surfaces/Snow_qbArR0/High/qbArR0_tier_1/Textures/T_qbArR0_4K_B'}
for n,p in T.items():
    t=u.AssetExportTask(); t.object=u.load_asset(p); t.filename=D+n+'.png'
    t.automated=True; t.prompt=False; t.replace_identical=True
    print(n, u.Exporter.run_asset_export_task(t))
