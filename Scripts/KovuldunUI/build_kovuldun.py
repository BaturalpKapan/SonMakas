"""Run inside the open Unreal Editor (remote execution).
Builds /Game/UI/WBP_Kovuldun: the 'KOVULDUN' (fired) screen.
Style copied from WBP_TrackSwitchQTE (Roboto, rounded boxes, header accent bar,
'GECE VARDIYASI' signature); the amber accent becomes red.
Only a Widget Blueprint: no C++ class, no buttons, no game logic."""
import unreal as u, json, pathlib, traceback
W = pathlib.Path(r'C:\Users\TR\Desktop\UnrealProjects\SonMakas\Scripts\KovuldunUI')
BASE = '/Game/UI/WBP_IlkSeferTamamlandi'   # plain UserWidget with a CanvasPanel root ('Ekran'); only used as an empty shell
DST = '/Game/UI/WBP_Kovuldun'
ROBOTO = u.load_object(None, '/Engine/EngineFonts/Roboto.Roboto')

# Colours (linear, like the QTE widget's specified colours)
RED       = u.LinearColor(0.578, 0.0052, 0.0273, 1.0)   # #C8102E
RED_DIM   = u.LinearColor(0.42, 0.045, 0.035, 1.0)      # header line (QTE: amber dim 0.58,0.40,0.18)
RED_SIG   = u.LinearColor(0.30, 0.085, 0.075, 1.0)      # signature (QTE: 0.24,0.32,0.29)
OFFWHITE  = u.LinearColor(0.896269, 0.863157, 0.791298, 1.0)  # same as QTE body text
GREY      = u.LinearColor(0.62, 0.60, 0.58, 1.0)
GREY_DIM  = u.LinearColor(0.450786, 0.46, 0.45, 1.0)    # QTE hint grey, de-greened
PANEL     = u.LinearColor(0.0075, 0.0035, 0.0035, 0.97) # QTE panel 0.0056,0.0123,0.0176,0.97 -> red-black
PANEL_OUT = u.LinearColor(0.16, 0.022, 0.020, 1.0)
SUBPANEL  = u.LinearColor(0.030, 0.010, 0.010, 1.0)
SUB_OUT   = u.LinearColor(0.11, 0.025, 0.022, 1.0)
SEP       = u.LinearColor(0.075, 0.018, 0.016, 1.0)
TRACK     = u.LinearColor(0.045, 0.014, 0.012, 1.0)

def gp(o, n):
    try: return o.get_editor_property(n)
    except Exception: return None

def dump(bp):
    pref = bp.get_path_name() + ':WidgetTree.'
    def walk(w):
        d = {'name': w.get_name(), 'class': w.get_class().get_name(), 'visibility': str(gp(w, 'visibility'))}
        sl = w.slot
        if isinstance(sl, u.CanvasPanelSlot):
            L = sl.get_layout(); a = L.anchors; o = L.offsets
            d['slot'] = dict(anchors=[a.minimum.x, a.minimum.y, a.maximum.x, a.maximum.y], offsets=[o.left, o.top, o.right, o.bottom],
                             alignment=[L.alignment.x, L.alignment.y], z=sl.get_z_order())
        if isinstance(w, u.TextBlock):
            f = w.get_editor_property('font')
            c = w.get_editor_property('color_and_opacity').specified_color
            d.update(text=str(w.get_text()), font=f.font_object.get_name() if f.font_object else None, typeface=str(f.typeface_font_name),
                     size=f.size, letter_spacing=f.letter_spacing, color=[c.r, c.g, c.b, c.a])
        if isinstance(w, u.Image):
            b = w.get_editor_property('brush'); t = b.tint_color.specified_color; os_ = b.outline_settings; oc = os_.color.specified_color
            co = w.get_editor_property('color_and_opacity')
            d.update(tint=[t.r, t.g, t.b, t.a], color_and_opacity=[co.r, co.g, co.b, co.a], draw_as=str(b.draw_as),
                     radius=os_.corner_radii.x, outline=[oc.r, oc.g, oc.b, oc.a], outline_width=os_.width)
        if isinstance(w, u.PanelWidget): d['children'] = [walk(c) for c in w.get_all_children()]
        return d
    ws = [w for w in u.ObjectIterator(u.Widget) if w.get_path_name().startswith(pref)]
    return {'asset': bp.get_path_name(), 'roots': [walk(w) for w in ws if w.get_parent() is None and w.get_outer().get_name() == 'WidgetTree' and (w.slot is None)]}

def rbox(img, tint, radius=0.0, outline=None, width=0.0):
    b = img.get_editor_property('brush')
    b.draw_as = u.SlateBrushDrawType.ROUNDED_BOX
    b.tint_color = u.SlateColor(specified_color=tint)
    o = b.outline_settings
    o.corner_radii = u.Vector4(radius, radius, radius, radius)
    o.color = u.SlateColor(specified_color=outline or tint)
    o.width = width
    o.rounding_type = u.SlateBrushRoundingType.FIXED_RADIUS
    b.outline_settings = o
    img.set_editor_property('brush', b)

def place(w, x, y, wd, h, z, anchors=(0, 0, 0, 0), align=(0, 0)):
    sl = w.slot
    L = sl.get_layout()
    L.anchors = u.Anchors(minimum=u.Vector2D(anchors[0], anchors[1]), maximum=u.Vector2D(anchors[2], anchors[3]))
    L.offsets = u.Margin(left=x, top=y, right=wd, bottom=h)
    L.alignment = u.Vector2D(*align)
    sl.set_layout(L); sl.set_auto_size(False); sl.set_z_order(z)

def text(w, s, size, face, color, spacing=0, justify=u.TextJustify.LEFT, wrap=False):
    f = w.get_editor_property('font')
    f.font_object = ROBOTO; f.size = size; f.typeface_font_name = face; f.letter_spacing = spacing
    w.set_editor_property('font', f)
    w.set_editor_property('color_and_opacity', u.SlateColor(specified_color=color))
    w.set_editor_property('justification', justify)
    w.set_editor_property('auto_wrap_text', wrap)
    w.set_text(s)

try:
    if u.EditorAssetLibrary.does_asset_exist(DST):   # rebuild: only ever replaces this script's own asset
        old = u.load_asset(DST)
        u.get_editor_subsystem(u.AssetEditorSubsystem).close_all_editors_for_asset(old)
        assert u.EditorAssetLibrary.delete_asset(DST), 'could not delete old ' + DST
    base = u.load_asset(BASE)
    (W / 'before.json').write_text(json.dumps({'note': 'Shell duplicated from ' + BASE + ' before its children were removed', 'shell': dump(base)}, indent=1, ensure_ascii=False), encoding='utf-8')
    bp = u.EditorAssetLibrary.duplicate_asset(BASE, DST)
    assert bp, 'duplicate failed'
    bp.modify()
    tree = [o for o in u.ObjectIterator(u.WidgetTree) if o.get_outer() == bp][0]
    pref = bp.get_path_name() + ':WidgetTree.'
    root = [w for w in u.ObjectIterator(u.CanvasPanel) if w.get_path_name() == pref + 'Ekran'][0]
    root.clear_children()

    def add(cls, name, parent=root):
        w = u.new_object(cls, tree, name)
        parent.add_child_to_canvas(w)
        w.set_editor_property('visibility', u.SlateVisibility.HIT_TEST_INVISIBLE)
        return w

    FULL = (0, 0, 1, 1)
    # Background: near-black overlay + soft dark-red edge (three stacked outlines)
    ov = add(u.Image, 'Img_Overlay'); rbox(ov, u.LinearColor(0.0, 0.0, 0.0, 0.75)); place(ov, 0, 0, 0, 0, 0, FULL)
    # 16 stacked transparent boxes with growing outline width -> smooth dark-red edge gradient (no texture needed)
    for i in range(1, 17):
        v = add(u.Image, 'Decor_Vignette_%02d' % i)
        rbox(v, u.LinearColor(0, 0, 0, 0), 0, u.LinearColor(0.30, 0.0, 0.012, 0.022), 14 * i); place(v, 0, 0, 0, 0, 1, FULL)

    # Centred panel group (Anim_Intro would target this)
    PW, PH = 880, 282
    grp = add(u.CanvasPanel, 'Grp_Panel'); place(grp, 0, 0, PW, PH, 10, (0.5, 0.5, 0.5, 0.5), (0.5, 0.5))
    g = lambda cls, name: add(cls, name, grp)
    sh = g(u.Image, 'Decor_PanelShadow'); rbox(sh, u.LinearColor(0, 0, 0, 0.35), 20); place(sh, -5, 8, PW + 10, PH, -2)
    pn = g(u.Image, 'Decor_Panel'); rbox(pn, PANEL, 16, PANEL_OUT, 1); place(pn, 0, 0, PW, PH, -1)
    ac = g(u.Image, 'Decor_HeaderAccent'); rbox(ac, RED, 2); place(ac, 28, 22, 4, 45, 1)
    st = g(u.TextBlock, 'Label_Station'); text(st, u"GECE VARDİYASI  /  AMİR'DEN TEBLİGAT", 11, 'Bold', RED_DIM, 120); place(st, 46, 19, 600, 22, 4)
    tt = g(u.TextBlock, 'Txt_Title'); text(tt, u'KOVULDUN', 58, 'Bold', RED, 60); place(tt, 44, 38, 600, 78, 4)
    up = g(u.Image, 'Decor_UyariPanel'); rbox(up, SUBPANEL, 9, SUB_OUT, 1); place(up, PW - 188, 24, 160, 70, 1)
    ul = g(u.TextBlock, 'Label_Uyari'); text(ul, u'UYARI SINIRI', 10, 'Bold', GREY_DIM, 90); place(ul, PW - 172, 32, 136, 18, 4)
    uy = g(u.TextBlock, 'Txt_Uyari'); text(uy, u'3 / 3', 29, 'Bold', RED); place(uy, PW - 172, 50, 136, 40, 5)
    sp = g(u.Image, 'Decor_Separator'); rbox(sp, SEP); place(sp, 28, 132, PW - 56, 1, 1)
    rs = g(u.TextBlock, 'Txt_Reason'); text(rs, u'Uyarı sınırı aşıldı. Makas kontrolü zamanında yapılmadı.', 21, 'Medium', OFFWHITE, wrap=True); place(rs, 28, 152, PW - 56, 62, 4)
    tr = g(u.Image, 'Decor_TimeTrack'); rbox(tr, TRACK, 3); place(tr, 28, 214, PW - 56, 6, 3)
    hn = g(u.TextBlock, 'Label_Hint'); text(hn, u'Vardiyan sona erdi. Kulübenin anahtarını teslim et.', 13, 'Regular', GREY_DIM); place(hn, 28, 236, 600, 26, 4)
    sg = g(u.TextBlock, 'Label_Signature'); text(sg, u'GECE VARDİYASI', 9, 'Bold', RED_SIG, 120); place(sg, PW - 203, 240, 180, 20, 4)

    # Fade layer on top of everything, transparent for now
    fd = add(u.Image, 'Img_Fade'); rbox(fd, u.LinearColor(0, 0, 0, 1)); place(fd, 0, 0, 0, 0, 100, FULL)
    fd.set_editor_property('render_opacity', 0.0)   # hidden via RenderOpacity so a fade animation can raise it (colour stays opaque)

    u.BlueprintEditorLibrary.compile_blueprint(bp)
    u.BlueprintEditorLibrary.compile_blueprint(bp)  # 2nd pass: compiler has now fixed the widget GUID map
    cdo = u.get_default_object(bp.generated_class())
    vars_ = {}
    for n in ['Txt_Title', 'Txt_Reason', 'Txt_Uyari', 'Img_Fade', 'Grp_Panel']:
        try: cdo.get_editor_property(n); vars_[n] = True
        except Exception as e: vars_[n] = str(e)
    print('KOV_VARS', vars_)
    assert u.EditorAssetLibrary.save_loaded_asset(bp, False)
    (W / 'after.json').write_text(json.dumps(dump(bp), indent=1, ensure_ascii=False), encoding='utf-8')
    u.get_editor_subsystem(u.AssetEditorSubsystem).open_editor_for_assets([bp])
    print('KOV_BUILD_OK', DST)
except Exception:
    (W / 'build_error.txt').write_text(traceback.format_exc(), encoding='utf-8')
    print('KOV_BUILD_FAIL'); raise
