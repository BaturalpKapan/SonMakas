// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include <Components/BoxComponent.h>
#include "Trains/Train.h"
#include <GameFramework/SpringArmComponent.h>
#include <Camera/CameraComponent.h>
#include "TunnelCameraComponen.generated.h"






UCLASS( ClassGroup=(Custom), meta=(BlueprintSpawnableComponent) )
class SONMAKAS_API UTunnelCameraComponen : public UActorComponent
{
	GENERATED_BODY()

public:	
	// Sets default values for this component's properties
	UTunnelCameraComponen();

protected:
	// Called when the game starts
	virtual void BeginPlay() override;

public:	
	// Called every frame
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	UBoxComponent* boxComponent = nullptr;
	
	UFUNCTION()
	void CameraDown(AActor* OverlappedActor, AActor* OtherActor);
	UFUNCTION()
	void CameraUp(AActor* OverlappedActor, AActor* OtherActor);
	UPROPERTY()
	TObjectPtr<USpringArmComponent> springArm = nullptr;
	UPROPERTY()
	TObjectPtr<UCameraComponent> camera = nullptr;
	ATrain* Train;
	FRotator NewRot;
	FRotator OldRotation;
	float OldLength = 0.f;     // tunelden onceki kol uzunlugu
	float TargetLength = 0.f;  // kolun gitmesi gereken uzunluk
	bool bCameraDown = false;
	bool bCameraUp = false;
};
