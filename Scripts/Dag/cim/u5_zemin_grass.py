# Step 4: add GrassMedium LayerSample -> LandscapeGrassOutput(LGT_GrassMedium) to M_IstasyonZemini.
# Backup was made by file copy beforehand (Saved/DagYedek/*_once_cim.uasset). Changes nothing else.
import unreal
MEL = unreal.MaterialEditingLibrary
P = "/Game/Materials/M_IstasyonZemini"
m = unreal.load_asset(P)
exprs = MEL.get_material_expressions(m)
kinds = {}
for e in exprs:
    kinds[e.get_class().get_name()] = kinds.get(e.get_class().get_name(), 0) + 1
print("BEFORE", len(exprs), kinds)
existing_go = [e for e in exprs if isinstance(e, unreal.MaterialExpressionLandscapeGrassOutput)]
if existing_go:
    raise SystemExit("Grass output already present - abort: %s" % [e.get_name() for e in existing_go])
blend = [e for e in exprs if isinstance(e, unreal.MaterialExpressionLandscapeLayerBlend)][0]
names = [str(l.get_editor_property("layer_name")) for l in blend.get_editor_property("layers")]
print("LAYERS", len(names), names)
pos = (blend.get_editor_property("material_expression_editor_x"), blend.get_editor_property("material_expression_editor_y"))
x0, y0 = pos[0], pos[1] + 1600

ls = MEL.create_material_expression(m, unreal.MaterialExpressionLandscapeLayerSample, x0, y0)
ls.set_editor_property("parameter_name", "GrassMedium")
ls.set_editor_property("preview_weight", 0.0)
go = MEL.create_material_expression(m, unreal.MaterialExpressionLandscapeGrassOutput, x0 + 350, y0)
gi = unreal.GrassInput()
gi.set_editor_property("name", "GrassMedium")
gi.set_editor_property("grass_type", unreal.load_asset("/Game/Cevre/Cim/LGT_GrassMedium"))
go.set_editor_property("grass_types", [gi])
print("GO PINS", MEL.get_material_expression_input_names(go))
print("CONNECT", MEL.connect_material_expressions(ls, "", go, "GrassMedium"))
MEL.recompile_material(m)
after = MEL.get_material_expressions(m)
print("AFTER", len(after))
print("SAVE", unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
src = MEL.get_inputs_for_material_expression(m, go)
print("GO INPUT", [s.get_name() if s else None for s in src])
