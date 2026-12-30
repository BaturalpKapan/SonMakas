import unreal, math
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = sub.get_all_level_actors()
spl = [a for a in acts if a.get_actor_label() == 'Baglanti_R_P4'][0].get_components_by_class(unreal.SplineComponent)[0]
W = unreal.SplineCoordinateSpace.WORLD
def off(p):
    k = spl.find_input_key_closest_to_world_location(p); q = spl.get_location_at_spline_input_key(k, W)
    return math.hypot(p.x - q.x, p.y - q.y)
tubes = sorted([a for a in acts if a.get_actor_label().startswith('DAG_Tunel_Tup_')], key=lambda a: a.get_actor_label())
mx = 0; mxs = 0
for t in tubes:
    tr = t.get_actor_transform()
    o = [off(tr.transform_location(unreal.Vector(x, 0, 0))) for x in (0, 150, 300, 450, 600)]
    mx = max(mx, max(o)); print('TUP', t.get_actor_label(), 'sapma bas/orta/son cm', [round(v, 1) for v in o])
RI = 380
for a, b in zip(tubes, tubes[1:]):
    ta, tb = a.get_actor_transform(), b.get_actor_transform()
    # b'nin baslangic duvar noktalarini a'nin yerel uzayina tasi; a'nin duvarina (|y|=RI) gore radyal fark
    st = []
    for y in (RI, -RI):
        for z in (100, 320):
            wb = tb.transform_location(unreal.Vector(0, y, z)); la = ta.inverse_transform_location(wb)
            st.append(abs(abs(la.y) - RI)); st.append(abs(la.z - z))
    s = max(st); mxs = max(mxs, s)
    print('EK', a.get_actor_label(), '->', b.get_actor_label(), 'duvar basamagi %.2f cm, aci farki %.2f deg' % (s, b.get_actor_rotation().yaw - a.get_actor_rotation().yaw))
print('MAX_SAPMA_CM', round(mx, 2), 'MAX_BASAMAK_CM', round(mxs, 2))
for p in [a for a in acts if a.get_actor_label().startswith('DAG_Tunel_Agzi_')]:
    print('AGIZ', p.get_actor_label(), 'sapma', round(off(p.get_actor_location()), 2), p.get_actor_rotation(), p.get_folder_path())
print('SAYI tup', len(tubes), 'lamba', len([a for a in acts if a.get_actor_label().startswith('DAG_TunelLamba_')]), 'isik', len([a for a in acts if a.get_actor_label().startswith('DAG_TunelIsik_')]),
      'istinat', len([a for a in acts if 'Istinat' in a.get_actor_label()]))
