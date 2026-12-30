// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Internationalization/Text.h"
#include "MakasInfo.generated.h"


UCLASS( ClassGroup=(Custom), meta=(BlueprintSpawnableComponent) )
class SONMAKAS_API UMakasInfo : public UActorComponent
{
	GENERATED_BODY()

public:	
	// Sets default values for this component's properties
	UMakasInfo();

protected:
	// Called when the game starts
	virtual void BeginPlay() override;

public:	
	// Called every frame
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
private:
	UPROPERTY(EditInstanceOnly, Category = "Makas Ayrım Seçenekleri")
	FText DuzYol;
	UPROPERTY(EditInstanceOnly, Category = "Makas Ayrım Seçenekleri")
	FText Ayrim;
public:
	FText GetDuzYol() { return DuzYol; }
	FText GetAyrim() { return Ayrim; }
		
};
