import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/LevelSequence','LevelSequence')):
    print('LS', a.package_name)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
print('PIE', ues.get_game_world())
for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    for obj in [x] + list(x.get_components_by_class(unreal.ActorComponent)):
        for p in ['VarisSequence','AgirCekimSequence','KolAnimasyonu']:
            try:
                v = obj.get_editor_property(p)
                print('REF', x.get_actor_label(), obj.get_name(), p, v.get_path_name() if v else None, x.get_actor_location())
            except Exception: pass
    if isinstance(x, unreal.LevelSequenceActor):
        print('LSA', x.get_actor_label(), x.get_sequence())
