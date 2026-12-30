import unreal as u
gw = u.UnrealEditorSubsystem().get_game_world()
if gw:
    for w in u.ObjectIterator(u.UserWidget):
        if w.get_class().get_name() == 'WBP_TreneBin_C' and w.get_world() == gw: w.remove_from_parent()
les = u.get_editor_subsystem(u.LevelEditorSubsystem)
if les.is_in_play_in_editor(): les.editor_request_end_play()
print('TB_STOPPED')
