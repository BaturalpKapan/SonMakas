"""Run inside the open Unreal Editor (remote execution).
Builds /Game/UI/WBP_TreneBin: non-blocking 'TRENE BİN' HUD prompt.
Brushes copied live from WBP_TrackSwitchQTE (Decor_Panel, Decor_PanelShadow, Decor_HeaderAccent shape,
Decor_TimerPanel sub-panel), fonts Roboto like every project WBP. Accent = QTE 'YAN HAT' green.
Only a Widget Blueprint: no C++, no logic, no animations."""
import unreal as u, json, pathlib, traceback
W = pathlib.Path(r'C:\Users\TR\Desktop\UnrealProjects\SonMakas\Scripts\TreneBinUI')
BASE = '/Game/UI/WBP_IlkSeferTamamlandi'   # plain UserWidget with CanvasPanel root 'Ekran' (empty shell, its children are removed in the copy)
QTE = '/Game/UI/WBP_TrackSwitchQTE'
DST = '/Game/UI/WBP_TreneBin'
ROBOTO = u.load_object(None, '/Engine/EngineFonts/Roboto.Roboto')

GREEN     = u.LinearColor(0.2747, 0.5711, 0.5029, 1.0)  # QTE Label_Btn_Ayrim / rails
GREEN_DIM = u.LinearColor(0.150, 0.330, 0.290, 1.0)     # station label (QTE amber-dim equivalent)
TITLE     = u.LinearColor(0.887923, 0.846873, 0.760525, 1.0)  # QTE Label_Title
HINT      = u.LinearColor(0.450786, 0.520996, 0.502886, 1.0)  # QTE Label_Hint
LAMP_ON   = u.LinearColor(0.10, 0.85, 0.32, 1.0)
LAMP_OFF  = u.LinearColor(0.045, 0.012, 0.010, 1.0)

def qte_widget(name):
    bp = u.load_asset(QTE); p = bp.get_path_name() + ':WidgetTree.' + name
    return [w for w in u.ObjectIterator(u.Widget) if w.get_path_name() == p][0]

def copy_brush(dst, src_name, tint=None):
    b = qte_widget(src_name).get_editor_property('brush')
    if tint is not None:
        b.tint_color = u.SlateColor(specified_color=tint)
        o = b.outline_settings; o.color = u.SlateColor(specified_color=tint); b.outline_settings = o
    dst.set_editor_property('brush', b)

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
    sl = w.slot; L = sl.get_layout()
    L.anchors = u.Anchors(minimum=u.Vector2D(anchors[0], anchors[1]), maximum=u.Vector2D(anchors[2], anchors[3]))
    L.offsets = u.Margin(left=x, top=y, right=wd, bottom=h)
    L.alignment = u.Vector2D(*align)
    sl.set_layout(L); sl.set_auto_size(False); sl.set_z_order(z)

def text(w, s, size, face, color, spacing=0):
    f = w.get_editor_property('font')
    f.font_object = ROBOTO; f.size = size; f.typeface_font_name = face; f.letter_spacing = spacing
    w.set_editor_property('font', f)
    w.set_editor_property('color_and_opacity', u.SlateColor(specified_color=color))
    w.set_text(s)

try:
    if u.EditorAssetLibrary.does_asset_exist(DST):   # rebuild only ever replaces this script's own asset
        old = u.load_asset(DST)
        u.get_editor_subsystem(u.AssetEditorSubsystem).close_all_editors_for_asset(old)
        assert u.EditorAssetLibrary.delete_asset(DST), 'could not delete old ' + DST
    bp = u.EditorAssetLibrary.duplicate_asset(BASE, DST); assert bp, 'duplicate failed'
    bp.modify()
    tree = [o for o in u.ObjectIterator(u.WidgetTree) if o.get_outer() == bp][0]
    pref = bp.get_path_name() + ':WidgetTree.'
    root = [w for w in u.ObjectIterator(u.CanvasPanel) if w.get_path_name() == pref + 'Ekran'][0]
    root.clear_children()
    root.set_editor_property('visibility', u.SlateVisibility.SELF_HIT_TEST_INVISIBLE)

    def add(cls, name, parent=root):
        w = u.new_object(cls, tree, name)
        parent.add_child_to_canvas(w)
        w.set_editor_property('visibility', u.SlateVisibility.HIT_TEST_INVISIBLE)
        return w

    PW, PH = 520, 112
    grp = add(u.CanvasPanel, 'Grp_Panel')
    place(grp, 0, -128, PW, PH, 10, (0.5, 1, 0.5, 1), (0.5, 1))   # bottom-centre, above WBP_PeronGecis (-52)
    g = lambda cls, name: add(cls, name, grp)
    sh = g(u.Image, 'Decor_PanelShadow'); copy_brush(sh, 'Decor_PanelShadow'); place(sh, -5, 8, PW + 10, PH, -2)
    pn = g(u.Image, 'Decor_Panel');       copy_brush(pn, 'Decor_Panel');       place(pn, 0, 0, PW, PH, -1)
    ac = g(u.Image, 'Decor_HeaderAccent'); copy_brush(ac, 'Decor_HeaderAccent', GREEN); place(ac, 24, 22, 4, 68, 1)
    st = g(u.TextBlock, 'Label_Station'); text(st, u'SİNYAL YEŞİL  /  KALKIŞA HAZIR', 11, 'Bold', GREEN_DIM, 120); place(st, 42, 16, 380, 20, 4)
    tt = g(u.TextBlock, 'BaslikText');    text(tt, u'TRENE BİN', 29, 'Bold', TITLE, 60);   place(tt, 40, 34, 380, 44, 4)
    hn = g(u.TextBlock, 'AciklamaText');  text(hn, u'Biniş noktasına git', 13, 'Regular', HINT); place(hn, 42, 78, 380, 22, 4)

    # Signal head on the right: QTE timer sub-panel brush as housing, red lamp off, green lamp lit with a soft glow
    HX, HY, HW, HH = PW - 84, 14, 52, 84
    hs = g(u.Image, 'Decor_SignalHousing'); copy_brush(hs, 'Decor_TimerPanel'); place(hs, HX, HY, HW, HH, 1)
    LS = 24; lx = HX + (HW - LS) / 2
    r = g(u.Image, 'Decor_LampRed'); rbox(r, LAMP_OFF, LS / 2, u.LinearColor(0.09, 0.03, 0.025, 1), 1); place(r, lx, HY + 12, LS, LS, 3)
    for i, (grow, a) in enumerate([(14, 0.05), (9, 0.09), (5, 0.16)]):
        gl = g(u.Image, 'Decor_LampGlow_%d' % (i + 1))
        rbox(gl, u.LinearColor(LAMP_ON.r, LAMP_ON.g, LAMP_ON.b, a), (LS + 2 * grow) / 2)
        place(gl, lx - grow, HY + 48 - grow, LS + 2 * grow, LS + 2 * grow, 2)
    gn = g(u.Image, 'Decor_LampGreen'); rbox(gn, LAMP_ON, LS / 2, u.LinearColor(0.55, 1.0, 0.65, 1), 1.5); place(gn, lx, HY + 48, LS, LS, 3)

    # 'Is Variable' is protected in Python; try anyway and report
    isvar = {}
    for w in (tt, hn):
        for prop in ('is_variable', 'bIsVariable'):
            try: w.set_editor_property(prop, True); isvar[w.get_name()] = prop; break
            except Exception as e: isvar[w.get_name()] = 'protected: ' + str(e)[:80]
    print('TB_ISVAR_SET', isvar)

    u.BlueprintEditorLibrary.compile_blueprint(bp)
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    cdo = u.get_default_object(bp.generated_class())
    vars_ = {}
    for n in ['BaslikText', 'AciklamaText', 'Grp_Panel']:
        try: cdo.get_editor_property(n); vars_[n] = True
        except Exception as e: vars_[n] = False
    print('TB_VARS', vars_)
    assert u.EditorAssetLibrary.save_loaded_asset(bp, False)
    out = {}
    for w in u.ObjectIterator(u.Widget):
        if w.get_path_name().startswith(pref):
            par = w.get_parent()
            out[w.get_name()] = {'class': w.get_class().get_name(), 'parent': par.get_name() if par else None, 'vis': str(w.get_editor_property('visibility'))}
    (W / 'after.json').write_text(json.dumps({'asset': DST, 'vars': vars_, 'widgets': out}, indent=1, ensure_ascii=False), encoding='utf-8')
    u.get_editor_subsystem(u.AssetEditorSubsystem).open_editor_for_assets([bp])
    print('TB_BUILD_OK', DST)
except Exception:
    (W / 'build_error.txt').write_text(traceback.format_exc(), encoding='utf-8')
    print('TB_BUILD_FAIL'); raise
