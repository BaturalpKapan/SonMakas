// Fill out your copyright notice in the Description page of Project Settings.


#include "Railway/Switches/TrackSwitchLeverComponent.h"
#include "Components/SphereComponent.h"
#include "Railway/Switches/TrackSwitchComponent.h"
#include "LevelSequencePlayer.h"
#include "LevelSequenceActor.h"

// Sets default values for this component's properties
UTrackSwitchLeverComponent::UTrackSwitchLeverComponent()
{
	// Set this component to be initialized when the game starts, and to be ticked every frame.  You can turn these features
	// off to improve performance if you don't need them.
	PrimaryComponentTick.bCanEverTick = true;

	// ...
}


// Called when the game starts
void UTrackSwitchLeverComponent::BeginPlay()
{
	Super::BeginPlay();
	TSC = MakasAktoru->FindComponentByClass<UTrackSwitchComponent>();
	//TSC = track switch component
	if (!KolAnimasyonu) {
		return;
	}
	FMovieSceneSequencePlaybackSettings OynatmaAyarlari;
	OynatmaAyarlari.bAutoPlay = false;

	ALevelSequenceActor* LSA = nullptr;
	AnimasyonOynatici =  ULevelSequencePlayer::CreateLevelSequencePlayer(this, KolAnimasyonu, OynatmaAyarlari, LSA);
	AnimasyonAktoru = LSA;

	if (!AnimasyonAktoru or !AnimasyonOynatici) {
		return;
	}

	TArray<AActor*> HedefAktorler;
	HedefAktorler.Add(GetOwner());

	AnimasyonAktoru->SetBindingByTag("MakasKolu", HedefAktorler, false);
	// ...
	
}


// Called every frame
void UTrackSwitchLeverComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	USphereComponent* InteractionArea = GetOwner()->FindComponentByClass<USphereComponent>();
	if (!InteractionArea) {
		return;
	}
	TArray<AActor*> OverlappedActors;
	InteractionArea->GetOverlappingActors(OverlappedActors);
	bool playerInside = false;
	for (AActor* actor: OverlappedActors) {
		APawn* Pawn = Cast<APawn>(actor);
		if (Pawn && Pawn->IsPlayerControlled()) {
			playerInside = true;
			break;
		}
	}
	
	APlayerController* Controller = GetWorld()->GetFirstPlayerController();

	if ( Controller && Controller->WasInputKeyJustPressed(EKeys::E) && playerInside && TSC && AnimasyonOynatici && !AnimasyonOynatici->IsPlaying()) {
		
		MakasChanged = true;
		// lever animasyon kodu
		TSC->SetYanYolSecili(not TSC->IsYanYolSecili());
		if (TSC->IsYanYolSecili()) {
			AnimasyonOynatici->Play();
		}
		else if (!TSC->IsYanYolSecili()) {
			AnimasyonOynatici->PlayReverse();
		}
	}
}

