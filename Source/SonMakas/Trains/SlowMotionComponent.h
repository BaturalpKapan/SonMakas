// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "SlowMotionComponent.generated.h"


UCLASS( ClassGroup=(Custom), meta=(BlueprintSpawnableComponent) )
class SONMAKAS_API USlowMotionComponent : public UActorComponent
{
	GENERATED_BODY()

public:	
	// Sets default values for this component's properties
	USlowMotionComponent();

protected:
	// Called when the game starts
	virtual void BeginPlay() override;

public:	
	// Called every frame
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
	float CalculateTimeToSwitch();
	void StartSlowMotion();
	void EndSlowMotion();

private:
	float currentSpeed;
	float Hizlanma;
	float MaxSpeed;
	float Time;
	FVector SplineKonumu;
	FVector TrenKonumu;
	FVector TrenYonu;
	bool bSlowMotionAktif = false;
};
