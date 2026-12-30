import unreal as u, json, pathlib
W = pathlib.Path(r'C:\Users\TR\Desktop\UnrealProjects\SonMakas\Scripts\TreneBinUI')
out = {}
for asset in ['/Game/UI/WBP_TrackSwitchQTE', '/Game/UI/WBP_Kovuldun', '/Game/UI/WBP_PeronGecis', '/Game/UI/WBP_IlkSeferTamamlandi']:
    bp = u.load_asset(asset); pref = bp.get_path_name() + ':WidgetTree.'
    d = {}
    for w in u.ObjectIterator(u.Widget):
        if not w.get_path_name().startswith(pref): continue
        e = {'class': w.get_class().get_name(), 'vis': str(w.get_editor_property('visibility'))}
        if isinstance(w, u.Image):
            b = w.get_editor_property('brush'); t = b.tint_color.specified_color; o = b.outline_settings; oc = o.color.specified_color
            e.update(tint=[round(t.r,4), round(t.g,4), round(t.b,4), round(t.a,4)], draw=str(b.draw_as), radius=o.corner_radii.x, outline=[round(oc.r,4), round(oc.g,4), round(oc.b,4), round(oc.a,4)], ow=o.width)
        if isinstance(w, u.TextBlock):
            f = w.get_editor_property('font'); c = w.get_editor_property('color_and_opacity').specified_color
            e.update(text=str(w.get_text()), size=f.size, face=str(f.typeface_font_name), ls=f.letter_spacing, color=[round(c.r,4), round(c.g,4), round(c.b,4), round(c.a,4)],
                     shadow=str(w.get_editor_property('shadow_color_and_opacity')), outline_size=f.outline_settings.outline_size)
        sl = w.slot
        if isinstance(sl, u.CanvasPanelSlot):
            L = sl.get_layout(); e['slot'] = [L.anchors.minimum.x, L.anchors.minimum.y, L.offsets.left, L.offsets.top, L.offsets.right, L.offsets.bottom]
        d[w.get_name()] = e
    out[asset] = d
(W / 'style_probe.json').write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')
print('PROBE_OK')
