import unreal, math
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = sub.get_all_level_actors()
lamps = sorted([a for a in acts if a.get_actor_label().startswith('DAG_TunelLamba_')], key=lambda a: a.get_actor_label())
for lp in lamps:
    p = lp.get_actor_location(); fw = lp.get_actor_forward_vector()
    # lambanin 400 cm onunden (tunel ortasi civari) duvara dogru iz; lambanin kendisi haric
    s = unreal.Vector(p.x + fw.x * 400, p.y + fw.y * 400, p.z)
    e = unreal.Vector(p.x - fw.x * 100, p.y - fw.y * 100, p.z)
    hits = unreal.SystemLibrary.line_trace_multi(lp, s, e, unreal.TraceTypeQuery.ECC_VISIBILITY, True, [lp], unreal.DrawDebugTrace.NONE, True)
    out = []
    for h in hits:
        t = h.to_tuple()
        ip = t[5]; ha = t[9]
        out.append((ha.get_actor_label() if ha else None, round(math.hypot(ip.x - p.x, ip.y - p.y) * (1 if (ip.x - p.x) * fw.x + (ip.y - p.y) * fw.y >= 0 else -1), 1), bool(t[1])))
    print('DOGRULA', lp.get_actor_label(), 'duvar isabetleri (lambaya gore cm, + = tunel icine dogru):', out)
