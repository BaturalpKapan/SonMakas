import unreal
les = unreal.LevelEditorSubsystem()
print("PIE", les.is_in_play_in_editor())
if les.is_in_play_in_editor():
    les.editor_request_end_play(); print("END PIE requested")
lgt = unreal.load_asset("/Game/Cevre/Cim/LGT_GrassMedium")
vs = list(lgt.get_editor_property("grass_varieties"))
print("N", len(vs))
g = vs[0]
import re
for n in ["grass_mesh","grass_density","grass_density_quality","use_grid","placement_jitter","start_cull_distance","end_cull_distance","start_cull_distance_quality","end_cull_distance_quality","min_lod","scaling","scale_x","scale_y","scale_z","random_rotation","align_to_surface","use_landscape_lightmap","cast_dynamic_shadow","cast_contact_shadow","receives_decals","keep_instance_buffer_cpu_copy","weight_attenuates_max_scale","max_scale_weight_attenuation","override_materials","lighting_channels","instance_world_position_offset_disable_distance","shadow_cache_invalidation_behavior","enable_density_scaling"]:
    try:
        v = g.get_editor_property(n)
        try: v = (v.get_editor_property("default"), str(v.get_editor_property("per_quality")) if hasattr(v,"per_quality") or True else "")
        except Exception: pass
        print(" ", n, "=", v)
    except Exception as e:
        print(" ", n, "ERR", e)
for i,g in enumerate(vs): print(i, g.get_editor_property("grass_mesh").get_path_name(), g.get_editor_property("grass_density").get_editor_property("default"))
