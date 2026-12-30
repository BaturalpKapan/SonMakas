// Fill out your copyright notice in the Description page of Project Settings.


#include "Railway/QTE/TrackSwitchQTEComponent.h"
#include "Engine/Engine.h"
#include "UI/TrackSwitchQTEWidget.h"
#include "Railway/Switches/MakasInfo.h"
#include <Railway/Switches/TrackSwitchComponent.h>
#include "Game/SonMakasGameMode.h"
#include "Kismet/GameplayStatics.h"
#include "Trains/SlowMotionComponent.h"
#include "LevelSequenceActor.h"

// Sets default values for this component's properties
UTrackSwitchQTEComponent::UTrackSwitchQTEComponent()
{
	// Set this component to be initialized when the game starts, and to be ticked every frame.  You can turn these features
	// off to improve performance if you don't need them.
	PrimaryComponentTick.bCanEverTick = true;

	// ...
}


// Called when the game starts
void UTrackSwitchQTEComponent::BeginPlay()
{
	Super::BeginPlay();
	
	
}


// Called every frame
void UTrackSwitchQTEComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	if (State == EQTEState::AwaitingInput) {
		QTEElapsedTime = GetWorld()->GetRealTimeSeconds() - QTEtime;
		if (QTEElapsedTime >= 4.0f) {
			SubmitChoice(EQTEResult::Timeout);
			return;
		}
		
		if (QTEWidget) {
			QTEWidget->SetRemainingTime(FMath::Max(0.f, 4.0f - QTEElapsedTime));
			QTEWidget->SetProgressBar(FMath::Max(0.f, 4.0f - QTEElapsedTime));
		}
	}
	else if (EaseOut) {
		GetWorld()->GetFirstPlayerController()->SetViewTargetWithBlend(CameraBeforeQTE, 0.75f);
		GetWorld()->GetTimerManager().SetTimer(EaseOutTimerHandle,this, &UTrackSwitchQTEComponent::StopQTE,0.76f,false);
		EaseOut = false;

	}
	// ...
}
void UTrackSwitchQTEComponent::StartQTE(USlowMotionComponent* SlowMo) {
	if (State != EQTEState::Idle) {
		return;
	}
	else {
		APlayerController* PC =	GetWorld()->GetFirstPlayerController();
		CameraBeforeQTE = PC->GetViewTarget();
		SlowMoComponent = SlowMo;
		if (!QTEWidgetClass) {
			UE_LOG(LogTemp, Warning, TEXT("%s: QTEWidgetClass atanmamis."), *GetNameSafe(GetOwner()));
			return;
		}

		UMakasInfo* MakasInfo = GetOwner()->FindComponentByClass<UMakasInfo>();
		if (!MakasInfo) {
			UE_LOG(LogTemp, Warning, TEXT("%s: MakasInfo bulunamadi."), *GetNameSafe(GetOwner()));
			return;
		}

		QTEWidget = CreateWidget<UTrackSwitchQTEWidget>(
			GetWorld(),
			QTEWidgetClass
		);
		

		if (!QTEWidget) {
			UE_LOG(LogTemp, Warning, TEXT("%s: QTE widget olusturulamadi."), *GetNameSafe(GetOwner()));
			return;
		}
		SlowMoComponent->StartSlowMotion();
		if (AgirCekimSequence)
		{
			FMovieSceneSequencePlaybackSettings Settings;
			ALevelSequenceActor* OutActor = nullptr;
			SequencePlayer = ULevelSequencePlayer::CreateLevelSequencePlayer(GetWorld(), AgirCekimSequence, Settings, OutActor);
			SequenceActor = OutActor;

			if (SequencePlayer && SequenceActor)
			{
				SequenceActor->SetBindingByTag(TEXT("Makas"), { GetOwner() });
				SequencePlayer->Play();
			}
		}
		State = EQTEState::Preparing;
		FText DuzYol = MakasInfo->GetDuzYol();
		FText Ayrim = MakasInfo->GetAyrim();
		if (ASonMakasGameMode* GameMode = GetWorld()->GetAuthGameMode<ASonMakasGameMode>()) {
			int32 WarningCount = GameMode->GetWarningCount();
			int32 maxWarningCount = GameMode->GetMaxWarningCount();
			QTEWidget->SetRemainingTimeouts(maxWarningCount - WarningCount, maxWarningCount);
		}
		else {
			UE_LOG(LogTemp, Warning, TEXT("%s: GameMode ASonMakasGameMode degil, amir sayaci calismayacak."), *GetNameSafe(GetOwner()));
		}
		QTEWidget->SetQTEComponent(this);
		QTEWidget->SetButtonText(DuzYol, Ayrim);
		QTEWidget->AddToViewport();
		QTEtime = GetWorld()->GetRealTimeSeconds();
		State = EQTEState::AwaitingInput;
	}
}

void UTrackSwitchQTEComponent::SubmitChoice(EQTEResult result) {
	if (State != EQTEState::AwaitingInput) {
		return;
	}
	QTEResult = result;
	if(result == EQTEResult::DuzYol || result == EQTEResult::Ayrim || result == EQTEResult::Timeout){
		State = EQTEState::Completed;
		if (QTEWidget) {
			QTEWidget->RemoveFromParent();
			QTEWidget = nullptr;
		}
		SlowMoComponent->EndSlowMotion();
		SequencePlayer->Pause();
		EaseOut = true;
	}
	if (result == EQTEResult::DuzYol) {
		UTrackSwitchComponent* TSComponent = GetOwner()->FindComponentByClass<UTrackSwitchComponent>();
		QTEResult = EQTEResult::DuzYol;
		if (TSComponent) TSComponent->SetYanYolSecili(false);
	}
	else if (result == EQTEResult::Ayrim) {
		UTrackSwitchComponent* TSComponent = GetOwner()->FindComponentByClass<UTrackSwitchComponent>();
		QTEResult = EQTEResult::Ayrim;
		if (TSComponent) TSComponent->SetYanYolSecili(true);
	}
	else if (result == EQTEResult::Timeout) {
		if (ASonMakasGameMode* GameMode = GetWorld()->GetAuthGameMode<ASonMakasGameMode>()) {
			bool MaxWarning = GameMode->WidgetTimeoutWarningCount();
			if (MaxWarning) {
					ShowKovuldunScreen();
				UGameplayStatics::SetGamePaused(GetWorld(), true);
			}
		}
	}

}

void UTrackSwitchQTEComponent::ResetQTE() {
	State = EQTEState::Idle;
}

void UTrackSwitchQTEComponent::ShowKovuldunScreen() {
	KovuldunWidget = CreateWidget<UUserWidget>(
		GetWorld(),
		KovuldunWidgetClass
	);
	KovuldunWidget->AddToViewport();
}

void UTrackSwitchQTEComponent::StopQTE() {
	if (SequencePlayer) SequencePlayer->Stop();
	if (SequenceActor) SequenceActor->Destroy();
	SequencePlayer = nullptr;
	SequenceActor = nullptr;
}





