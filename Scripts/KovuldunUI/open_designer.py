import unreal as u
bp=u.load_asset('/Game/UI/WBP_Kovuldun')
print('OPEN', u.get_editor_subsystem(u.AssetEditorSubsystem).open_editor_for_assets([bp]))
