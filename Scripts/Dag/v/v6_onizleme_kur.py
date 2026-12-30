import unreal
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools()
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
SETS = ['DampSand','ForestFloor','GrayRocks','Mountainside','RockFace','RockyTrail']
TMP = '/Game/Cevre/Dag/Yuzeyler/_tmp'
for a in sub.get_all_level_actors():
    if a.get_actor_label().startswith('TMP_Yuzey'): sub.destroy_actor(a)
sph = unreal.load_asset('/Engine/BasicShapes/Sphere'); pln = unreal.load_asset('/Engine/BasicShapes/Plane')
Z = 40000.0; X0 = 0.0; Y0 = 0.0
for i, s in enumerate(SETS):
    p = '%s/M_tmp_%s' % (TMP, s)
    m = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset('M_tmp_%s' % s, TMP, unreal.Material, unreal.MaterialFactoryNew())
    MEL.delete_all_material_expressions(m); m.set_editor_property('use_material_attributes', True)
    c = MEL.create_material_expression(m, unreal.MaterialExpressionMaterialFunctionCall, -400, 0)
    c.set_material_function(EAL.load_asset('/Game/Cevre/Dag/Yuzeyler/MF_Yuzey_%s' % s))
    MEL.connect_material_property(c, 'Yuzey', unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
    MEL.recompile_material(m)
    st = MEL.get_statistics(m); print('DERLE', s, 'PS', st.num_pixel_shader_instructions, 'tex', st.num_pixel_texture_samples)
    y = Y0 + (i - 2.5) * 700
    a = sub.spawn_actor_from_object(sph, unreal.Vector(X0, y, Z + 250), unreal.Rotator(0, 0, 0)); a.set_actor_scale3d(unreal.Vector(4, 4, 4))
    a.static_mesh_component.set_material(0, m); a.set_actor_label('TMP_Yuzey_Kure_%s' % s)
    b = sub.spawn_actor_from_object(pln, unreal.Vector(X0, y, Z - 300), unreal.Rotator(0, 0, 0)); b.set_actor_scale3d(unreal.Vector(6.5, 6.5, 1))
    b.static_mesh_component.set_material(0, m); b.set_actor_label('TMP_Yuzey_Duz_%s' % s)
