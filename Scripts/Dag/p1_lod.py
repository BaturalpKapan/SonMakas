import unreal
exec(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/f_ortak.py').read())
names = [n for n in dir(unreal.LandscapeProxy) if any(k in n.lower() for k in ['lod', 'nanite', 'screen', 'distribution', 'tessel', 'virtual'])]
print('API', names)
doc = unreal.LandscapeProxy.__doc__ or ''
for line in doc.splitlines():
    l = line.lower()
    if any(k in l for k in ['lod', 'nanite', 'screen_size', 'distribution']): print('DOC', line.strip()[:200])
for lab, L in LS.items():
    print('==', lab, L.get_class().get_name(), 'LandscapeGUID?')
    for p in ['static_lighting_lod', 'max_lod_level', 'lod_distance_factor', 'lod_falloff', 'component_screen_size_to_use_sub_sections', 'lod0_screen_size', 'lod0_distribution_setting', 'lod_distribution_setting', 'scalable_lod0_screen_size', 'scalable_lod0_distribution_setting', 'scalable_lod_distribution_setting', 'enable_nanite', 'nanite_lod_index', 'non_nanite_virtual_shadow_map_constant_depth_bias', 'use_dynamic_material_instance', 'b_use_scalable_lod_settings', 'use_scalable_lod_settings', 'tessellation_component_screen_size']:
        try: print('  ', p, L.get_editor_property(p))
        except Exception as e: pass
    cs = L.get_components_by_class(unreal.LandscapeComponent)
    c = cs[0]
    for p in ['forced_lod', 'lod_bias', 'lod0_screen_size_override', 'lod0_distribution_setting_override', 'lod_distribution_setting_override', 'override_lod0_screen_size', 'override_lod0_distribution_setting', 'override_lod_distribution_setting']:
        try: print('   comp', p, sorted(set(str(x.get_editor_property(p)) for x in cs)))
        except Exception as e: pass
    print('   ncomp', len(cs), 'quads', c.get_editor_property('component_size_quads') if hasattr(c, 'component_size_quads') else '')
