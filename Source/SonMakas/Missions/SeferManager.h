// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "SeferManager.generated.h"


UCLASS( ClassGroup=(Custom), meta=(BlueprintSpawnableComponent) )
class SONMAKAS_API USeferManager : public UActorComponent
{
	GENERATED_BODY()

public:	
	// Sets default values for this component's properties
	USeferManager();
	UPROPERTY(BlueprintReadOnly, Category = "Sefer")
	int seferCounter = 0;

protected:
	// Called when the game starts
	virtual void BeginPlay() override;
	bool trainMove = false;
	bool trainStop = false;
	bool trainWaiting = false;

public:	
	// Called every frame
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

		
};
