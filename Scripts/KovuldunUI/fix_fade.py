"""Img_Fade was built with ColorAndOpacity alpha 0, so RenderOpacity animation (x 0) never showed.
Make the colour opaque and hide it with RenderOpacity 0 instead. Does not touch animations."""
import unreal as u
P='/Game/UI/WBP_Kovuldun'
assert not u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor(), 'PIE running'
bp=u.load_asset(P)
pkg_dirty_before=bp.get_outermost().is_dirty() if hasattr(bp.get_outermost(),'is_dirty') else 'unknown'
pref=bp.get_path_name()+':WidgetTree.'
img=[w for w in u.ObjectIterator(u.Image) if w.get_path_name()==pref+'Img_Fade'][0]
b=img.get_editor_property('brush')
print('BEFORE color', img.get_editor_property('color_and_opacity'), 'tint', b.tint_color.specified_color, 'render_opacity', img.get_editor_property('render_opacity'), 'vis', img.get_editor_property('visibility'), 'z', img.slot.get_z_order())
print('ANIMS', [a.get_name() for a in u.ObjectIterator(u.WidgetAnimation) if a.get_outer()==bp], 'dirty_before', pkg_dirty_before)
bp.modify(); img.modify()
img.set_editor_property('color_and_opacity', u.LinearColor(1,1,1,1))   # brush tint is already opaque black
img.set_editor_property('render_opacity', 0.0)
u.BlueprintEditorLibrary.compile_blueprint(bp)
print('SAVE', u.EditorAssetLibrary.save_loaded_asset(bp, False))
print('AFTER color', img.get_editor_property('color_and_opacity'), 'render_opacity', img.get_editor_property('render_opacity'))
