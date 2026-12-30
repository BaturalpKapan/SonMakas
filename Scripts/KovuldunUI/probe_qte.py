import unreal as u, json, pathlib
bp = u.load_asset('/Game/UI/WBP_TrackSwitchQTE')
pref = bp.get_path_name() + ':WidgetTree.'
out = {}
for w in u.ObjectIterator(u.Widget):
    if not w.get_path_name().startswith(pref): continue
    d = {}
    if isinstance(w, u.Image):
        b = w.get_editor_property('brush')
        d = dict(tint=str(b.tint_color), draw_as=str(b.draw_as), outline=str(b.outline_settings), res=str(b.resource_object), color=str(w.get_editor_property('color_and_opacity')))
    elif isinstance(w, u.TextBlock):
        f = w.get_editor_property('font')
        d = dict(letter_spacing=f.letter_spacing, font_obj=f.font_object.get_path_name() if f.font_object else None, shadow=str(w.get_editor_property('shadow_color_and_opacity')), shadow_off=str(w.get_editor_property('shadow_offset')))
    elif isinstance(w, u.Button):
        st = w.get_editor_property('widget_style')
        d = dict(normal=str(st.normal), hovered=str(st.hovered))
    out[w.get_name()] = d
pathlib.Path(r'C:\Users\TR\Desktop\UnrealProjects\SonMakas\Scripts\KovuldunUI\qte_style_probe.json').write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')
print('PROBE_OK', len(out), u.EditorAssetLibrary.does_asset_exist('/Game/UI/WBP_Kovuldun'))
