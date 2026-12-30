import unreal
assert not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(), 'PIE acik'
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print('DIRTY_ONCE', [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
gol = unreal.load_asset('/Game/Cinematics/LS_Gol_KameraTuru')
sigs = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='P3_Gol_IstasyonSinyali']
print('SINYAL', len(sigs))
sig = sigs[0]
sig.modify()
sig.set_editor_property('VarisSequence', gol)
print('P3 VarisSequence', sig.get_editor_property('VarisSequence').get_path_name())
print('KAYIT harita', unreal.EditorLoadingAndSavingUtils.save_map(world, '/Game/Maps/TrainStatiton_Halka'))
seq = unreal.load_asset('/Game/LevelSequences/LS_MakasAgirCekim')
print('AGIR CEKIM baglamalar', [str(b.get_display_name()) for b in seq.get_bindings()])
