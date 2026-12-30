import unreal
MEL = unreal.MaterialEditingLibrary
m = unreal.load_asset('/Game/Materials/M_IstasyonZemini')
ex = MEL.get_material_expressions(m)
vm = [e for e in ex if isinstance(e, unreal.MaterialExpressionLandscapeVisibilityMask)]
print('EXISTING VM', len(vm))
v = vm[0] if vm else MEL.create_material_expression(m, unreal.MaterialExpressionLandscapeVisibilityMask, -640, 640)
print('VM', v.get_name())
print('CONNECT', MEL.connect_material_property(v, '', unreal.MaterialProperty.MP_OPACITY_MASK))
print('BLEND', m.get_editor_property('blend_mode'))
MEL.recompile_material(m)
print('SAVE', unreal.EditorAssetLibrary.save_asset('/Game/Materials/M_IstasyonZemini', only_if_is_dirty=False))
print('N', [e.get_name() for e in MEL.get_material_expressions(m)])
print('STATS', MEL.get_statistics(m))
