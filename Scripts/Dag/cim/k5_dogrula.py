import unreal
MEL = unreal.MaterialEditingLibrary
mf = unreal.load_asset("/Game/Cevre/Dag/Yuzeyler/MF_Yuzey_GrassMedium")
for e in MEL.get_material_function_expressions(mf):
    if isinstance(e, unreal.MaterialExpressionFunctionInput):
        v = e.get_editor_property("preview_value")
        print("K5", e.get_editor_property("input_name"), [round(v.get_editor_property(k), 3) for k in "xyzw"])
    if isinstance(e, unreal.MaterialExpressionTextureSample):
        print("K5TEX", e.get_editor_property("texture").get_name())
