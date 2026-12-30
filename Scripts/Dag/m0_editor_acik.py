import unreal
aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
print([m for m in dir(aes) if not m.startswith('_')])
asset = unreal.load_asset('/Game/Materials/M_IstasyonZemini')
for n in ('find_editor_for_asset','is_asset_editor_open','get_all_edited_assets'):
    if hasattr(aes,n):
        try: print(n, getattr(aes,n)(asset) if n!='get_all_edited_assets' else getattr(aes,n)())
        except Exception as e: print(n,'ERR',e)
