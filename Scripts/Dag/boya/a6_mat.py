import unreal
m = unreal.load_asset('/Game/Materials/M_IstasyonZemini')
ex = unreal.MaterialEditingLibrary.get_material_expressions(m)
from collections import Counter
print(Counter(type(e).__name__ for e in ex))
for e in ex:
    if isinstance(e, unreal.MaterialExpressionLandscapeLayerBlend):
        print('LB', e.get_name(), [(l.get_editor_property('layer_name'), str(l.get_editor_property('blend_type'))) for l in e.get_editor_property('layers')])
    if isinstance(e, (unreal.MaterialExpressionLandscapeLayerWeight, unreal.MaterialExpressionLandscapeLayerSample)):
        print(type(e).__name__, e.get_editor_property('parameter_name'))
    if isinstance(e, unreal.MaterialExpressionCustom):
        print('CUSTOM', e.get_editor_property('code')[:300])
