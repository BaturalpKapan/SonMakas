# Measure editor frame time (200 ticks) + grass instance count; writes Saved/cim_olc.txt
import unreal, time, os
OUT = os.path.join(unreal.Paths.project_saved_dir(), "cim_olc.txt")
tag = globals().get("TAG", "olc")
st = {"d": [], "h": None}
def count():
    w = unreal.EditorLevelLibrary.get_editor_world()
    tot, ncomp = 0, 0
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.LandscapeProxy):
        for c in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
            ncomp += 1; tot += c.get_instance_count()
    return ncomp, tot
def tick(dt):
    st["d"].append(dt)
    if len(st["d"]) >= 200:
        unreal.unregister_slate_post_tick_callback(st["h"])
        d = sorted(st["d"][20:])
        avg = sum(d) / len(d)
        nc, ni = count()
        with open(OUT, "a") as f:
            f.write(f"{time.strftime('%H:%M:%S')} {tag} avg_ms={avg*1000:.2f} med_ms={d[len(d)//2]*1000:.2f} p95_ms={d[int(len(d)*.95)]*1000:.2f} grass_comps={nc} grass_inst={ni}\n")
        unreal.SystemLibrary.execute_console_command(None, "grass.PrintMemory")
st["h"] = unreal.register_slate_post_tick_callback(tick)
print("registered", OUT)
