import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
found = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.EditorAssetLibrary.load_blueprint_class('/Game/Blueprints/BP_BinisIsareti'))
print('found', [(a.get_name(), list(a.tags)) for a in found])
for a in found:
    print('destroy', eas.destroy_actor(a))
print('left', len(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.EditorAssetLibrary.load_blueprint_class('/Game/Blueprints/BP_BinisIsareti'))))
