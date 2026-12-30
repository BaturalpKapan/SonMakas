// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "TrackSwitchLeverComponent.generated.h"


class UTrackSwitchComponent;
class ULevelSequence;
class ULevelSequencePlayer;
class ALevelSequenceActor;


UCLASS(ClassGroup = (Custom), meta = (BlueprintSpawnableComponent))
class SONMAKAS_API UTrackSwitchLeverComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	// Sets default values for this component's properties
	UTrackSwitchLeverComponent();
	bool const IsMakasChanged() const { return MakasChanged; }

protected:
	// Called when the game starts
	virtual void BeginPlay() override;

public:
	// Called every frame
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	bool MakasChanged = false;
	UPROPERTY(EditInstanceOnly, Category = "Makas")
	TObjectPtr<AActor> MakasAktoru = nullptr;
	UTrackSwitchComponent* TSC;

	UPROPERTY(EditAnywhere, Category = "Makas|Animasyon") // level sequence editörden atayacağız
	TObjectPtr<ULevelSequence> KolAnimasyonu = nullptr;

	UPROPERTY(Transient)
	TObjectPtr<ULevelSequencePlayer> AnimasyonOynatici = nullptr; // animasyonu oynatacak olan bileşen

	UPROPERTY(Transient)
	TObjectPtr<ALevelSequenceActor> AnimasyonAktoru = nullptr; // animasyon ilem animasyonuın oynatılacağı aktörün brileşmesini , eşleşmesini sağlayan aktör
};
