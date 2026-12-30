import unreal as u
bp = u.load_asset('/Game/UI/WBP_TreneBin')
print('TB_EXISTS', bp is not None, bp.generated_class() if bp else None, u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name())
