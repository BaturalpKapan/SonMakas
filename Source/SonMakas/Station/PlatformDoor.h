// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "PlatformDoor.generated.h"
class ATargetPoint;
class UBoxComponent;


UCLASS( ClassGroup=(Custom), meta=(BlueprintSpawnableComponent) )
class SONMAKAS_API UPlatformDoor : public UActorComponent
{
	GENERATED_BODY()
	UPROPERTY(EditInstanceOnly, Category = "Gecis")
	TObjectPtr<ATargetPoint> HedefNokta;

public:	
	// Sets default values for this component's properties
	UPlatformDoor();

protected:
	// Called when the game starts
	virtual void BeginPlay() override;
	UBoxComponent* InteractionArea = nullptr;
	FVector HedefKonum = FVector::ZeroVector;
	bool playerInside = false;
	APlayerController* Controller = nullptr;

public:	
	// Called every frame
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

		
};
