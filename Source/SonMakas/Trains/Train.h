// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Train.generated.h"

UCLASS()
class SONMAKAS_API ATrain : public AActor
{
	GENERATED_BODY()
	
public:	
	// Sets default values for this actor's properties
	ATrain();
	enum class ETrainState : uint8
	{
		InSpline,
		Free
	};

protected:
	// Called when the game starts or when spawned
	virtual void BeginPlay() override;
	
	ETrainState State = ETrainState::Free;

public:	
	// Called every frame
	virtual void Tick(float DeltaTime) override;
	bool const GetIsSplineClose() const { return IsSplineClose; }
	void SetIsSplineClose(bool splineClose) { IsSplineClose = splineClose; 	if (GEngine)
	{
		GEngine->AddOnScreenDebugMessage(1, 1.0f, FColor::Green,
			FString::Printf(TEXT("SplineClose: %d"), splineClose));
	}
	}
	ETrainState GetTrainState() { return State; }
	void SetTrainState(ETrainState state) { State = state; }
private:
	bool IsSplineClose = false;
	


};
