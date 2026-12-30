# Diagnose grass material: usage flags, compile errors, MI parents/textures, mesh slots
import unreal
MEL = unreal.MaterialEditingLibrary
EAL = unreal.EditorAssetLibrary
G = "/Game/Cevre/Cim"
m = unreal.load_asset(G + "/Materials/M_Cim_Bitki")
print("M", m)
for p in ("blend_mode", "shading_model", "two_sided", "used_with_instanced_static_meshes",
          "used_with_static_lighting", "used_with_nanite", "opacity_mask_clip_value"):
    try: print("PROP", p, m.get_editor_property(p))
    except Exception as e: print("PROP", p, "ERR", e)
try: print("STATS", MEL.get_statistics(m))
except Exception as e: print("STATS ERR", e)
exprs = MEL.get_material_expressions(m)
print("NEXPR", len(exprs))
for e in exprs:
    extra = ""
    if isinstance(e, unreal.MaterialExpressionTextureSampleParameter2D):
        extra = f"{e.get_editor_property('parameter_name')} {e.get_editor_property('texture')} {e.get_editor_property('sampler_type')}"
    if isinstance(e, unreal.MaterialExpressionMaterialFunctionCall):
        extra = str(e.get_editor_property('material_function'))
    print("EXPR", e.get_class().get_name(), extra)
for f in ("get_material_compile_errors",):
    print("HAS", f, hasattr(MEL, f))
for p in EAL.list_assets(G, recursive=True):
    a = unreal.load_asset(p)
    if isinstance(a, unreal.MaterialInstanceConstant):
        print("MI", a.get_name(), "parent", a.get_editor_property("parent"))
        for tp in a.get_editor_property("texture_parameter_values"):
            print("   TP", tp.parameter_info.name, tp.parameter_value.get_path_name() if tp.parameter_value else None)
    elif isinstance(a, unreal.StaticMesh):
        print("SM", a.get_name(), [ (str(s.material_slot_name), s.material_interface.get_path_name() if s.material_interface else None) for s in a.get_editor_property("static_materials")])
    elif isinstance(a, unreal.Texture2D):
        print("TEX", a.get_name(), a.get_editor_property("compression_settings"), a.get_editor_property("srgb"))
