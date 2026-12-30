import unreal as u, traceback, pathlib
ROOT = pathlib.Path(u.Paths.project_dir()).resolve()
PATH = '/Game/UI/WBP_TrackSwitchQTE'

def place(w, x, y, wd, h):
    sl = w.slot
    L = sl.get_layout()
    L.anchors = u.Anchors(minimum=u.Vector2D(0.5, 1.0), maximum=u.Vector2D(0.5, 1.0))
    L.offsets = u.Margin(left=x, top=y, right=wd, bottom=h)
    L.alignment = u.Vector2D(0.0, 0.0)
    sl.set_layout(L)

try:
    bp = u.load_asset(PATH)
    pref = bp.get_path_name() + ':WidgetTree.'
    W = {w.get_name(): w for w in u.ObjectIterator(u.Widget) if w.get_path_name().startswith(pref)}
    bp.modify()
    hint, rt, ref = W['Label_Hint'], W['RemainingTimeouts'], W['RemainingTime']
    hint.modify(); hint.slot.modify(); rt.modify(); rt.slot.modify()

    # Footer row: shorten hint box so the counter fits between it and the signature
    place(hint, -492.0, -91.0, 540.0, 26.0)

    # New counter: footer row, right-aligned, ends just before Label_Signature (x=317)
    place(rt, 80.0, -91.0, 220.0, 26.0)
    rt.slot.set_z_order(4)
    rt.slot.set_auto_size(False)
    f = rt.get_editor_property('font')
    f.size = 13
    f.typeface_font_name = 'Bold'
    rt.set_editor_property('font', f)
    rt.set_editor_property('justification', u.TextJustify.RIGHT)
    rt.set_editor_property('color_and_opacity', ref.get_editor_property('color_and_opacity'))
    rt.set_editor_property('visibility', u.SlateVisibility.HIT_TEST_INVISIBLE)
    rt.set_text(u'Kalan hata hakkı: 3')

    u.BlueprintEditorLibrary.compile_blueprint(bp)
    assert u.EditorAssetLibrary.save_loaded_asset(bp, False)
    print('WBP_APPLY_OK')
except Exception:
    (ROOT / 'Scripts/QTEUI/apply_error.txt').write_text(traceback.format_exc())
    print('WBP_APPLY_FAIL'); raise
