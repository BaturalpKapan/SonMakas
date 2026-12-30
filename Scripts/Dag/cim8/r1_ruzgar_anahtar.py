# cim8: grass wind behind StaticSwitchParameter RuzgarAcik (default False). Wind graph kept intact.
import unreal
MEL = unreal.MaterialEditingLibrary
EAL = unreal.EditorAssetLibrary
MP = unreal.MaterialProperty
P = "/Game/Cevre/Cim/Materials/M_Cim_Bitki"
MIS = ["/Game/Cevre/Cim/Materials/MI_Cim_" + k for k in ("Medium01", "Medium02", "Celandine")]
m = unreal.load_asset(P)
print("STATS BEFORE", MEL.get_statistics(m))
ex = MEL.get_material_expressions(m)
for e in ex:
    if isinstance(e, unreal.MaterialExpressionStaticSwitchParameter):
        print("EXISTING SWITCH", e.get_editor_property("parameter_name"))
wf = [e for e in ex if isinstance(e, unreal.MaterialExpressionMaterialFunctionCall)
      and e.get_editor_property("material_function")
      and e.get_editor_property("material_function").get_name() == "SimpleGrassWind"]
print("WIND NODES", len(wf))
assert len(wf) == 1
wf = wf[0]
x = wf.get_editor_property("material_expression_editor_x") + 300
y = wf.get_editor_property("material_expression_editor_y")
sw = MEL.create_material_expression(m, unreal.MaterialExpressionStaticSwitchParameter, x, y)
sw.set_editor_property("parameter_name", "RuzgarAcik")
sw.set_editor_property("default_value", False)
sw.set_editor_property("group", "Ruzgar")
z = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, x - 200, y + 200)
z.set_editor_property("constant", unreal.LinearColor(0, 0, 0, 0))
print("IN NAMES", MEL.get_material_expression_input_names(sw))
print("T", MEL.connect_material_expressions(wf, "", sw, "True"))
print("F", MEL.connect_material_expressions(z, "", sw, "False"))
print("WPO", MEL.connect_material_property(sw, "", MP.MP_WORLD_POSITION_OFFSET))
MEL.recompile_material(m)
print("SAVE M", EAL.save_asset(P, only_if_is_dirty=False))
print("STATS AFTER", MEL.get_statistics(m))
for p in MIS:
    mi = unreal.load_asset(p)
    try:
        v = MEL.get_material_instance_static_switch_parameter_value(mi, "RuzgarAcik")
    except Exception as e:
        v = "ERR %s" % e
    print("MI", mi.get_name(), "RuzgarAcik =", v)
    print("SAVE MI", EAL.save_asset(p, only_if_is_dirty=False))
