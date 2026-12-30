# READ-ONLY: draw each layer's albedo into a transient 512 RT and export PNG (full tile + 1/8 center crop)
import unreal as u
W='C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BalastV2/katman_onizleme'
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
R=u.RenderingLibrary
T={'Yamac':'/Game/Cevre/Mountainside/mountainside_diff_4k','Kaya':'/Game/Cevre/RockFace/rock_face_diff_4k',
'DampSand':'/Game/Cevre/DampSand/damp_sand_diff_4k','ForestFloor':'/Game/Cevre/ForestFloor/forest_floor_diff_4k',
'GrayRocks':'/Game/Cevre/GrayRocks/gray_rocks_diff_4k','RockyTrail':'/Game/Cevre/RockyTrail/rocky_trail_diff_4k',
'BrownMud':'/Game/Cevre/BrownMud/brown_mud_diff_4k','FarmSoil':'/Game/Cevre/FarmSoil/farm_soil_diff_4k',
'LeafyGrass':'/Game/Cevre/LeafyGrass/leafy_grass_diff_4k','Boulder':'/Game/Cevre/Boulder01/boulder_01_diff_4k',
'RockMoss':'/Game/Cevre/RockMossSet/rock_moss_set_02_diff_4k','GrassMedium':'/Game/Cevre/LeafyGrass/leafy_grass_diff_4k',
'GravelOnSoil':'/Game/Fab/Megascans/Surfaces/Gravel_on_Soil_rmrkzip0/High/rmrkzip0_tier_1/Textures/T_rmrkzip0_4K_B',
'Snow':'/Game/Fab/Megascans/Surfaces/Snow_qbArR0/High/qbArR0_tier_1/Textures/T_qbArR0_4K_B'}
for n,p in T.items():
    t=u.load_asset(p)
    print('TEX',n,t.blueprint_get_size_x(),t.blueprint_get_size_y(),t.get_editor_property('srgb'))
    for tag,cp,cs in [('',u.Vector2D(0,0),u.Vector2D(1,1)),('_yakin',u.Vector2D(0.4375,0.4375),u.Vector2D(0.125,0.125))]:
        rt=R.create_render_target2d(world,512,512,u.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
        cv,size,ctx=R.begin_draw_canvas_to_render_target(world,rt)
        cv.draw_texture(t,u.Vector2D(0,0),u.Vector2D(512,512),cp,cs,u.LinearColor(1,1,1,1),u.BlendMode.BLEND_OPAQUE,0.0,u.Vector2D(0.5,0.5))
        R.end_draw_canvas_to_render_target(world,ctx)
        R.export_render_target(world,rt,W,n+tag+'.png')
sub=u.get_editor_subsystem(u.EditorActorSubsystem)
for a in sub.get_all_level_actors():
    if isinstance(a,u.LandscapeProxy) and a.get_actor_label() in('Landscape3','Ag_Zemin_2_-1','Landscape'):
        print('SCALE',a.get_actor_label(),a.get_actor_scale3d())
