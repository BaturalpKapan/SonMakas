// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "StationSignal.generated.h"

class ULevelSequence;
class ULevelSequencePlayer;
class ALevelSequenceActor;
class USphereComponent;
class UBoardingMarkerComponent;

UCLASS()
class SONMAKAS_API AStationSignal : public AActor
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, Category = "Sinyal")
	TObjectPtr<UMaterialInterface> GreenMaterial;
	UPROPERTY(EditAnywhere, Category = "Sinyal")
	TObjectPtr<UMaterialInterface> RedMaterial;
	
public:	
	// Sets default values for this actor's properties
	AStationSignal();

protected:
	// Called when the game starts or when spawned
	virtual void BeginPlay() override;
	int playerEPressCount = 0;

public:	
	// Called every frame
	virtual void Tick(float DeltaTime) override;
public :
	enum class ESignalStationState : uint8
	{
		Green,
		WaitingForPlayer,
		Red
	};

private:
	ESignalStationState CurrentState = ESignalStationState::Red;

	UPROPERTY(EditDefaultsOnly, Category = "UI")
	TSubclassOf<class UUserWidget> TreneBinWidgetClass;
	UPROPERTY(EditInstanceOnly, Category = "UI")
	TSubclassOf<class UUserWidget> PeronWidgetClass;
	UPROPERTY()
	TObjectPtr<UUserWidget> TreneBin;
	UPROPERTY()
	TObjectPtr<UUserWidget> PeronWidget;
	void ShowWidget();
	UBoardingMarkerComponent* BoardingMarker;
	UPROPERTY(EditInstanceOnly, Category = "Sinematik")
	TObjectPtr<ULevelSequence> VarisSequence = nullptr;
	// Bu sinyalin sequence'i oyun boyunca bir kez oynar.
	bool bSequenceOynandi = false;
	UPROPERTY()
	TObjectPtr<ULevelSequencePlayer> SequencePlayer;

	UPROPERTY()
	TObjectPtr<ALevelSequenceActor> SequenceActor;
public:
	ESignalStationState GetSignalState() const { return CurrentState; }
	void SetSignalState(ESignalStationState signal) { CurrentState = signal; }
	void RemoveWidget();
	void PlaySequence();
	UFUNCTION()
	void DeleteSequence();



};



