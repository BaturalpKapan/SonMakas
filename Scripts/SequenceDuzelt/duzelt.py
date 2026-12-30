"""2 Aralik 2026: LS_MakasAgirCekim'den trene ait ve gereksiz baglamalari siler,
P3_Gol_IstasyonSinyali'ne LS_Gol_KameraTuru'nu atar. Yedekler: Scripts/SequenceDuzelt/yedek"""
import unreal
assert not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(), 'PIE acik'
try: unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
except Exception as e: print('close', e)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
g = lambda x: unreal.GuidLibrary.conv_guid_to_string(x)

seq = unreal.load_asset('/Game/LevelSequences/LS_MakasAgirCekim')
SIL = {'SM_SonMakas_Raybus_Blueprint2', 'LandscapeGizmoActiveActor0', 'SM_IstinatDuvari_Tas_6m', 'Ag_Zemin_2_-1'}
valid = {g(b.get_id()) for b in seq.get_bindings() if str(b.get_display_name()) not in SIL}
for b in list(seq.get_bindings()):
    if str(b.get_display_name()) in SIL:
        print('SILINDI', b.get_display_name()); b.remove()
for b in seq.get_bindings():
    for t in b.get_tracks():
        if isinstance(t, unreal.MovieScene3DAttachTrack):
            for s in list(t.get_sections()):
                tgt = g(s.get_constraint_binding_id().get_editor_property('guid'))
                if tgt not in valid:
                    print('ATTACH BOLUMU SILINDI ->', tgt); t.remove_section(s)
print('KALAN', [b.get_display_name() for b in seq.get_bindings()])
print('KAYIT seq', unreal.EditorAssetLibrary.save_loaded_asset(seq, False))

gol = unreal.load_asset('/Game/Cinematics/LS_Gol_KameraTuru')
for b in gol.get_bindings():
    try:
        r = unreal.SequencerTools.get_bound_objects(world, gol, [b], unreal.SequencerScriptingRange())
        print('GOL BAGLAMA', b.get_display_name(), [o.get_name() for x in r for o in x.bound_objects])
    except Exception as e: print('GOL BAGLAMA hata', b.get_display_name(), e)
sig = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='P3_Gol_IstasyonSinyali'][0]
sig.modify()
sig.set_editor_property('VarisSequence', gol)
print('P3 VarisSequence', sig.get_editor_property('VarisSequence'))
print('KAYIT harita', unreal.EditorLoadingAndSavingUtils.save_map(world, world.get_path_name().split('.')[0]))
