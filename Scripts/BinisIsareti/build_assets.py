import unreal
at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary

MAT = '/Game/Materials/M_BinisIsareti'
BP = '/Game/Blueprints/BP_BinisIsareti'

# ---- material ----
if eal.does_asset_exist(MAT):
    mat = eal.load_asset(MAT); print('material exists')
else:
    mat = at.create_asset('M_BinisIsareti', '/Game/Materials', unreal.Material, unreal.MaterialFactoryNew())
mat.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
MEL.delete_all_material_expressions(mat)
c = MEL.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -500, 0)
c.set_editor_property('constant', unreal.LinearColor(1.0, 0.75, 0.1, 1.0))
m = MEL.create_material_expression(mat, unreal.MaterialExpressionMultiply, -250, 0)
m.set_editor_property('const_b', 5.0)
MEL.connect_material_expressions(c, '', m, 'A')
MEL.connect_material_property(m, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
MEL.recompile_material(mat)
eal.save_asset(MAT)
print('material saved')

# ---- blueprint ----
if eal.does_asset_exist(BP):
    eal.delete_asset(BP); print('old BP deleted')
f = unreal.BlueprintFactory(); f.set_editor_property('parent_class', unreal.Actor)
bp = at.create_asset('BP_BinisIsareti', '/Game/Blueprints', unreal.Blueprint, f)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
handles = sds.k2_gather_subobject_data_for_blueprint(bp)
root = [x for x in handles if lib.is_root_component(lib.get_data(x))][0]
p = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=unreal.StaticMeshComponent, blueprint_context=bp)
h, fail = sds.add_new_subobject(p)
print('add', fail)
sds.rename_subobject(h, 'Isaret')
# mesh becomes root (DefaultSceneRoot is removed by the subsystem)
sds.make_new_scene_root(handles[0], h, bp); print('new root set')
handles = sds.k2_gather_subobject_data_for_blueprint(bp)
for hh in handles:
    d = lib.get_data(hh); o = lib.get_associated_object(d)
    print('comp', o, lib.is_root_component(d) if hasattr(lib, 'is_root_component') else '')
comp = lib.get_associated_object(lib.get_data(h))
comp.set_editor_property('static_mesh', unreal.load_asset('/Engine/BasicShapes/Cylinder'))
comp.set_material(0, mat)
comp.set_editor_property('relative_scale3d', unreal.Vector(1.5, 1.5, 0.02))
comp.set_collision_profile_name('NoCollision')
comp.set_editor_property('cast_shadow', False)
comp.set_editor_property('can_ever_affect_navigation', False)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
eal.save_asset(BP)
print('bp saved')



