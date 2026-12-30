import unreal
seq = unreal.load_asset('/Game/LevelSequences/LS_MakasAgirCekim')
g = lambda x: unreal.GuidLibrary.conv_guid_to_string(x)
print('range', seq.get_playback_start_seconds(), seq.get_playback_end_seconds())
for t in seq.get_tracks():
    print('MTRACK', t.get_class().get_name(), t.get_display_name())
    for s in t.get_sections():
        if isinstance(s, unreal.MovieSceneCameraCutSection):
            print('  cut ->', g(s.get_camera_binding_id().get_editor_property('guid')), s.get_start_frame() if s.has_start_frame() else '-inf', s.get_end_frame() if s.has_end_frame() else 'inf', 'active', s.is_active())
for b in seq.get_bindings():
    print('BIND', b.get_display_name(), g(b.get_id()), 'class', b.get_possessed_object_class().get_name() if b.get_possessed_object_class() else None, 'tmpl', b.get_object_template() is not None)
    for t in b.get_tracks():
        print('   TRACK', t.get_class().get_name(), t.get_display_name(), [ (s.is_active(), s.get_start_frame() if s.has_start_frame() else '-inf', s.get_end_frame() if s.has_end_frame() else 'inf') for s in t.get_sections()])
        if isinstance(t, unreal.MovieScene3DAttachTrack):
            for s in t.get_sections(): print('      attach ->', g(s.get_constraint_binding_id().get_editor_property('guid')), s.get_editor_property('attach_component_name'))
for tag in ['Makas']:
    print('TAG', tag, [g(x.get_editor_property('guid')) for x in seq.find_bindings_by_tag(tag)])
