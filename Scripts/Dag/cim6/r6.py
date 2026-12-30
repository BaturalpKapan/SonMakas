import unreal; print([n for n in dir(unreal.GameplayStatics) if "spawn" in n]); print([n for n in dir(unreal.EditorActorSubsystem) if "spawn" in n])
