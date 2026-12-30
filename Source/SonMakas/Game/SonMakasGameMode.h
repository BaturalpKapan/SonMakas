// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "SonMakasGameMode.generated.h"

/**
 *  Simple Game Mode for a top-down perspective game
 *  Sets the default gameplay framework classes
 *  Check the Blueprint derived class for the set values
 */
UCLASS(abstract)
class ASonMakasGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:

	/** Constructor */
	ASonMakasGameMode();
	bool WidgetTimeoutWarningCount() { 
		WarningCount += 1;
		if (WarningCount == MaxWarnings) {
			return true;
		}
		return false;
	}
	int32 GetWarningCount() { return WarningCount; }
	int32 GetMaxWarningCount() { return MaxWarnings; }
private:
	int32 WarningCount = 0;
	UPROPERTY(EditDefaultsOnly, Category = "Amir", meta = (ClampMin = "1"))
	int32 MaxWarnings = 3;

};
