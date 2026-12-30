"""Create the lake location title in Unreal; does not modify the map or sequence."""
import json
from pathlib import Path
import unreal as u

DEST = '/Game/UI/WBP_GolPeronu'
SOURCE = '/Game/UI/WBP_TreneBin'
TITLE = 'G\u00d6L PERONU'
REPORT = Path(u.Paths.project_saved_dir()) / 'GolPeronuUI'
REPORT.mkdir(parents=True, exist_ok=True)

assert not u.EditorAssetLibrary.does_asset_exist(DEST), 'Destination already exists; refusing to overwrite.'
source = u.load_asset(SOURCE)
assert source
prefix = source.get_path_name() + ':WidgetTree.'
original = {w.get_name(): w for w in u.ObjectIterator(u.Widget)
            if w.get_path_name().startswith(prefix)}
brushes = {name: original[name].get_editor_property('brush')
           for name in ('Decor_Panel', 'Decor_PanelShadow', 'Decor_HeaderAccent')}
font = original['BaslikText'].get_editor_property('font')
title_color = original['BaslikText'].get_editor_property('color_and_opacity')

bp = u.EditorAssetLibrary.duplicate_asset(SOURCE, DEST)
assert bp
bp.modify()
tree = next(t for t in u.ObjectIterator(u.WidgetTree) if t.get_outer() == bp)
prefix = bp.get_path_name() + ':WidgetTree.'
root = next(w for w in u.ObjectIterator(u.CanvasPanel)
            if w.get_path_name() == prefix + 'Ekran')
root.clear_children()
root.set_editor_property('visibility', u.SlateVisibility.HIT_TEST_INVISIBLE)

def add(cls, name, parent):
    w = u.new_object(cls, tree, name)
    parent.add_child_to_canvas(w)
    w.set_editor_property('visibility', u.SlateVisibility.HIT_TEST_INVISIBLE)
    return w

def place(w, x, y, width, height, z=0, anchor=(0, 0), alignment=(0, 0)):
    slot = w.slot
    layout = slot.get_layout()
    layout.anchors = u.Anchors(minimum=u.Vector2D(*anchor), maximum=u.Vector2D(*anchor))
    layout.alignment = u.Vector2D(*alignment)
    layout.offsets = u.Margin(left=x, top=y, right=width, bottom=height)
    slot.set_layout(layout)
    slot.set_auto_size(False)
    slot.set_z_order(z)

group = add(u.CanvasPanel, 'Grp_Panel', root)
place(group, 72, -80, 520, 104, 10, (0, 1), (0, 1))
shadow = add(u.Image, 'Decor_PanelShadow', group)
shadow.set_editor_property('brush', brushes['Decor_PanelShadow'])
place(shadow, -5, 8, 530, 104, -2)
panel = add(u.Image, 'Decor_Panel', group)
panel.set_editor_property('brush', brushes['Decor_Panel'])
place(panel, 0, 0, 520, 104, -1)
accent = add(u.Image, 'Decor_HeaderAccent', group)
accent.set_editor_property('brush', brushes['Decor_HeaderAccent'])
place(accent, 26, 28, 4, 48, 1)
title = add(u.TextBlock, 'BaslikText', group)
font.size = 36
font.typeface_font_name = 'Bold'
font.letter_spacing = 90
title.set_editor_property('font', font)
title.set_editor_property('color_and_opacity', title_color)
title.set_editor_property('justification', u.TextJustify.LEFT)
title.set_editor_property('auto_wrap_text', False)
title.set_text(TITLE)
place(title, 48, 24, 450, 60, 2)

u.BlueprintEditorLibrary.compile_blueprint(bp)
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert bp.generated_class(), 'Widget class did not compile'
assert u.EditorAssetLibrary.save_loaded_asset(bp, False)

def walk(widget):
    result = [widget]
    if isinstance(widget, u.PanelWidget):
        for child in widget.get_all_children():
            result += walk(child)
    return result

visible_widgets = walk(root)
texts = [str(w.get_text()) for w in visible_widgets if isinstance(w, u.TextBlock)]
assert texts == [TITLE], texts
assert len(visible_widgets) == 6, len(visible_widgets)
assert not any(isinstance(w, u.Button) for w in visible_widgets)
report = {'asset': DEST, 'texts': texts, 'compiled': True,
          'anchor': 'bottom-left', 'panel_size': [520, 104],
          'font': 'Roboto Bold', 'font_size': 36,
          'widgets': [w.get_name() for w in visible_widgets],
          'sequence_modified': False}
(REPORT / 'verified.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print('GOL_PERONU_WIDGET_OK ' + DEST)
