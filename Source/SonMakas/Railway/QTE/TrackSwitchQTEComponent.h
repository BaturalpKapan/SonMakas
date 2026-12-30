// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include <LevelSequencePlayer.h>
#include "TrackSwitchQTEComponent.generated.h"



class UTrackSwitchQTEComponent;
class UTrackSwitchQTEWidget;
class  USlowMotionComponent;
class ULevelSequence;

UENUM(BlueprintType)
enum class EQTEResult : uint8
{
	None,
	DuzYol,
	Ayrim,
	Timeout
};

UCLASS( ClassGroup=(Custom), meta=(BlueprintSpawnableComponent) )
class SONMAKAS_API UTrackSwitchQTEComponent : public UActorComponent
{
	GENERATED_BODY()

public:	
	// Sets default values for this component's properties
	UTrackSwitchQTEComponent();

protected:
	// Called when the game starts
	virtual void BeginPlay() override;

public:	
	// Called every frame
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
	enum class EQTEState : uint8
	{
		Idle,
		Preparing,
		AwaitingInput,
		Resolving,
		Completed
	};
	EQTEState GetQTEState() { return State; }
	void SetQTEState(EQTEState state) { State = state; }
	void StartQTE(USlowMotionComponent* SlowMo);
	void ResetQTE();
	void SubmitChoice(EQTEResult result);
	void StopQTE();
private:

	EQTEState State = EQTEState::Idle;
	EQTEResult QTEResult = EQTEResult::None;
	UPROPERTY(EditDefaultsOnly, Category = "QTE")
	TSubclassOf<UTrackSwitchQTEWidget> QTEWidgetClass;
	UPROPERTY(EditDefaultsOnly, Category = "Agir Cekim")
	TObjectPtr<ULevelSequence> AgirCekimSequence;

	UPROPERTY(Transient)
	TObjectPtr<UTrackSwitchQTEWidget> QTEWidget = nullptr;

	USlowMotionComponent* SlowMoComponent;

	UPROPERTY()
	TObjectPtr<ULevelSequencePlayer> SequencePlayer;

	UPROPERTY()
	TObjectPtr<ALevelSequenceActor> SequenceActor;

protected:
	UPROPERTY(EditDefaultsOnly, Category = "UI")
	TSubclassOf<class UUserWidget> KovuldunWidgetClass;

	UPROPERTY()
	TObjectPtr<UUserWidget> KovuldunWidget;

	void ShowKovuldunScreen();

	float QTEtime = 0.f;
	float QTEElapsedTime = 0.f;
	AActor* CameraBeforeQTE = nullptr;
	bool EaseOut = false;
	FTimerHandle EaseOutTimerHandle;


	
		
};
