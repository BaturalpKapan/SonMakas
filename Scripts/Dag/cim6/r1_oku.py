import unreal
lgt = unreal.load_asset("/Game/Cevre/Cim/LGT_GrassMedium")
for g in lgt.get_editor_property("grass_varieties"):
    f = lambda n: g.get_editor_property(n).get_editor_property("default")
    print("VAR", g.get_editor_property("grass_mesh").get_name(), "dens", f("grass_density"), "dq", g.get_editor_property("grass_density_quality").get_editor_property("default"),
          "start", f("start_cull_distance"), "end", f("end_cull_distance"),
          "sq", g.get_editor_property("start_cull_distance_quality").get_editor_property("default"),
          "eq", g.get_editor_property("end_cull_distance_quality").get_editor_property("default"),
          "scaling", g.get_editor_property("scaling"),
          [(round(s.min, 2), round(s.max, 2)) for s in (g.scale_x, g.scale_y, g.scale_z)])
    for n in ("min_lod", "use_grid", "placement_jitter", "random_rotation", "align_to_surface", "use_landscape_lightmap", "cast_dynamic_shadow"):
        try: print("   ", n, g.get_editor_property(n))
        except Exception as e: pass
