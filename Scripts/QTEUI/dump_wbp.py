import unreal as u, json, sys, traceback, pathlib
ROOT = pathlib.Path(u.Paths.project_dir()).resolve()
OUT = ROOT / 'Scripts/QTEUI' / (sys.argv[-1] if sys.argv[-1].endswith('.json') else 'dump.json')
PATH = '/Game/UI/WBP_TrackSwitchQTE'

def s(x):
    try: return str(x)
    except: return repr(x)

def gp(o, n):
    try: return o.get_editor_property(n)
    except Exception: return None

def vec2(v): return None if v is None else [v.x, v.y]

def slot_info(sl):
    if sl is None: return None
    d = {'class': sl.get_class().get_name()}
    if isinstance(sl, u.CanvasPanelSlot):
        L = sl.get_layout()
        a = L.anchors; o = L.offsets
        d.update(anchors=[a.minimum.x, a.minimum.y, a.maximum.x, a.maximum.y],
                 offsets=[o.left, o.top, o.right, o.bottom], alignment=vec2(L.alignment),
                 auto_size=sl.get_auto_size(), z=sl.get_z_order())
    for n in ['padding', 'horizontal_alignment', 'vertical_alignment', 'size']:
        v = gp(sl, n)
        if v is not None: d[n] = s(v)
    return d

def walk(w, depth=0):
    d = {'name': w.get_name(), 'class': w.get_class().get_name(), 'visibility': s(gp(w, 'visibility')),
         'slot': slot_info(w.slot), 'render_transform': s(gp(w, 'render_transform'))}
    if isinstance(w, u.TextBlock):
        f = w.get_editor_property('font')
        d['text'] = s(w.get_text()); d['font_size'] = f.size; d['font'] = s(f.font_object.get_name() if f.font_object else None)
        d['typeface'] = s(f.typeface_font_name); d['justification'] = s(gp(w, 'justification'))
        d['color'] = s(gp(w, 'color_and_opacity'))
    if isinstance(w, u.ProgressBar):
        d['percent'] = gp(w, 'percent'); d['fill_color'] = s(gp(w, 'fill_color_and_opacity'))
    if isinstance(w, u.SizeBox):
        for n in ['width_override', 'height_override', 'override_width_override', 'override_height_override', 'min_desired_width']:
            d[n] = gp(w, n)
    if isinstance(w, u.PanelWidget):
        d['children'] = [walk(c, depth + 1) for c in w.get_all_children()]
    return d

try:
    bp = u.load_asset(PATH)
    pref = bp.get_path_name() + ':WidgetTree.'
    ws = [w for w in u.ObjectIterator(u.Widget) if w.get_path_name().startswith(pref)]
    roots = [w for w in ws if w.get_parent() is None]
    data = {'asset': PATH, 'all': sorted(w.get_name() for w in ws), 'roots': [walk(r) for r in roots]}
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding='utf-8')
    print('WBP_DUMP_OK', OUT)
except Exception:
    (ROOT / 'Scripts/QTEUI/dump_error.txt').write_text(traceback.format_exc())
    print('WBP_DUMP_FAIL'); raise
