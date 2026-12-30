import unreal
t = unreal.load_asset('/Game/Maps/TrainStatiton_sharedassets/Toprak_LayerInfo')
for p in ('layer_name','blend_method','no_weight_blend','b_no_weight_blend','hardness','layer_usage_debug_color','phys_material','minimum_collision_relevance_weight','split_into_mesh_layers'):
    try: print(p, t.get_editor_property(p))
    except Exception as e: print(p, 'X')
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sub.get_all_level_actors():
    if isinstance(a, unreal.Landscape) and a.get_actor_label() in ('Landscape3','Landscape4','Ag_Zemin_2_-1'):
        print(a.get_actor_label(), 'targets', a.get_target_layer_names())
        for p in ('target_layers','editor_layer_settings','landscape_target_layers'):
            try: print('  ', p, a.get_editor_property(p))
            except Exception as e: print('  ', p, 'X', str(e)[:100])
try:
    f = unreal.LandscapeLayerInfoObjectFactory()
    print('FACTORY ok')
except Exception as e: print('FACTORY X', e)
print([x for x in dir(unreal) if 'LayerInfo' in x or 'TargetLayer' in x])
