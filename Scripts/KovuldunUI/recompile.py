import unreal as u
bp=u.load_asset('/Game/UI/WBP_Kovuldun')
u.BlueprintEditorLibrary.compile_blueprint(bp)
print('SAVE', u.EditorAssetLibrary.save_loaded_asset(bp, False))
u.BlueprintEditorLibrary.compile_blueprint(bp)
print('KOV_RECOMPILE_END')
