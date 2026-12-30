import unreal
seq = unreal.load_asset('/Game/Cinematics/LS_Gol_KameraTuru')
print('range', seq.get_playback_start_seconds(), seq.get_playback_end_seconds())
def g(x): return unreal.GuidLibrary.conv_guid_to_string(x)
for t in seq.get_tracks():
    print('MTRACK', t.get_class().get_name(), t.get_display_name())
    if isinstance(t, unreal.MovieSceneCameraCutTrack):
        for s in t.get_sections(): print('  cut ->', g(s.get_camera_binding_id().get_editor_property('guid')))
for b in seq.get_bindings():
    print('BIND', b.get_display_name(), g(b.get_id()), 'parent', b.get_parent().get_display_name() if b.get_parent() else '', 'class', b.get_possessed_object_class().get_name() if b.get_possessed_object_class() else None, 'tmpl', b.get_object_template() is not None)
    for t in b.get_tracks():
        print('   TRACK', t.get_class().get_name(), t.get_display_name())
        for s in t.get_sections():
            if isinstance(s, unreal.MovieScene3DAttachSection) or isinstance(s, unreal.MovieSceneActorReferenceSection):
                pass
            for ch in s.get_all_channels():
                try:
                    k = ch.get_keys()
                    if k: print('      CH', ch.channel_name, len(k), [(x.get_time().frame_number.value, x.get_value()) for x in k[:3]])
                except Exception: pass
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()] + [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
print('DIRTY', dirty)
