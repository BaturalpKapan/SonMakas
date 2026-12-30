import unreal, shutil, time, os, math
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
dc = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
print('DIRTY_CONTENT', [d.get_name() for d in dc]); print('DIRTY_MAP', [d.get_name() for d in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
sv = [d for d in dc if 'LS_MakasAgirCekim' not in d.get_name()]
if sv: print('SAVE_CONTENT', unreal.EditorLoadingAndSavingUtils.save_packages(sv, True))
print('SAVE_MAP', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
proj = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
dst = os.path.join(proj, 'Saved', 'DagYedek', 'TrainStatiton_Halka_%s_mf_isik_once.umap' % time.strftime('%Y%m%d_%H%M%S'))
shutil.copy2(os.path.join(proj, 'Content', 'Maps', 'TrainStatiton_Halka.umap'), dst); print('BACKUP', dst, os.path.getsize(dst))
acts = sub.get_all_level_actors()
spl = [a for a in acts if a.get_actor_label() == 'Baglanti_R_P4'][0].get_components_by_class(unreal.SplineComponent)[0]
W = unreal.SplineCoordinateSpace.WORLD
def dist_at(p):
    return spl.get_distance_along_spline_at_spline_input_key(spl.find_input_key_closest_to_world_location(p))
def off(p):
    d = dist_at(p); c = spl.get_location_at_distance_along_spline(d, W); return d, math.hypot(p.x-c.x, p.y-c.y), p.z - c.z
por = [a for a in acts if a.get_actor_label().startswith('DAG_Tunel_Agzi')]
for p in por: print('PORTAL', p.get_actor_label(), p.get_actor_location(), 'd', round(dist_at(p.get_actor_location())))
for a in acts:
    lcs = a.get_components_by_class(unreal.LightComponent)
    if not lcs: continue
    l = a.get_actor_label(); p = a.get_actor_location(); d, h, dz = off(p)
    if h < 3000:
        lc = lcs[0]
        print('LIGHT', l, type(a).__name__, a.get_folder_path(), 'loc', round(p.x), round(p.y), round(p.z), 'd', round(d), 'off', round(h), 'col', lc.get_editor_property('light_color'), 'int', lc.get_editor_property('intensity'))
for a in acts:
    if a.get_actor_label().startswith('DAG_TunelLamba_'):
        p = a.get_actor_location(); print('LAMBA', a.get_actor_label(), round(dist_at(p)), 'yaw', round(a.get_actor_rotation().yaw,1))
