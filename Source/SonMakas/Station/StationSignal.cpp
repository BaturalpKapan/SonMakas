// Fill out your copyright notice in the Description page of Project Settings.


#include "Station/StationSignal.h"
#include "Components/SphereComponent.h"
#include "Blueprint/UserWidget.h"
#include "Station/BoardingMarkerComponent.h"
#include "LevelSequence.h"
#include "LevelSequencePlayer.h"
#include "LevelSequenceActor.h"


// Sets default values
AStationSignal::AStationSignal()
{
 	// Set this actor to call Tick() every frame.  You can turn this off to improve performance if you don't need it.
	PrimaryActorTick.bCanEverTick = true;

}

// Called when the game starts or when spawned
void AStationSignal::BeginPlay()
{
	Super::BeginPlay();
	
}

// Called every frame
void AStationSignal::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	USphereComponent* InteractionArea = FindComponentByClass<USphereComponent>();
	if (!InteractionArea) return;
	TArray<AActor*> overlappedActors;
	InteractionArea->GetOverlappingActors(overlappedActors);

	bool playerInside = 0;
	for (AActor* overlappedObject : overlappedActors) {
		APawn* Pawn = Cast<APawn>(overlappedObject);
		if (Pawn && Pawn-> IsPlayerControlled()) {
			playerInside = true;
			break;
		}
	}
	
	APlayerController* Controller = GetWorld()->GetFirstPlayerController();
	if (!Controller) return;
	
	
	
	if (Controller->WasInputKeyJustPressed(EKeys::E) && playerInside && Controller && playerEPressCount%2==0) {
		UStaticMeshComponent* SignalMesh = FindComponentByTag<UStaticMeshComponent>(TEXT("StationSignal"));
		SignalMesh->SetMaterial(7,GreenMaterial);
		CurrentState = ESignalStationState::WaitingForPlayer;
		BoardingMarker = this->FindComponentByClass<UBoardingMarkerComponent>();
		if (BoardingMarker) {
			BoardingMarker->ShowBoardingMarker();
		}
		ShowWidget();
		playerEPressCount++;
	}
	else if(Controller->WasInputKeyJustPressed(EKeys::E) && playerInside && Controller && playerEPressCount % 2 == 1) {
		UStaticMeshComponent* SignalMesh = FindComponentByTag<UStaticMeshComponent>(TEXT("StationSignal"));
		SignalMesh->SetMaterial(7, RedMaterial);
		CurrentState = ESignalStationState::Red;
		playerEPressCount++;
	}

}
void AStationSignal::ShowWidget() {

	TreneBin = CreateWidget<UUserWidget>(
		GetWorld(),
		TreneBinWidgetClass
	);
	TreneBin->AddToViewport();
}

void AStationSignal::RemoveWidget() {
	if (TreneBin) {
		TreneBin->RemoveFromParent();
	}
}

void AStationSignal::PlaySequence() {
	
	if (!VarisSequence) return;
	if (bSequenceOynandi) return;
	bSequenceOynandi = true;

	FMovieSceneSequencePlaybackSettings Settings;
	Settings.bDisableMovementInput = true;
	Settings.bDisableLookAtInput = true;
	ALevelSequenceActor* OutActor = nullptr;
	SequencePlayer = ULevelSequencePlayer::CreateLevelSequencePlayer(GetWorld(), VarisSequence, Settings, OutActor);
	SequenceActor = OutActor;

	if (SequencePlayer && SequenceActor)
	{
		SequencePlayer->OnFinished.AddDynamic(this, &AStationSignal::DeleteSequence);
		APlayerController* PC = GetWorld()->GetFirstPlayerController();
		if (PC && PC->GetPawn())
		{
			PC->SetViewTarget(PC->GetPawn());
		}
		if (PeronWidgetClass)
		{
			PeronWidget = CreateWidget<UUserWidget>(GetWorld(), PeronWidgetClass);
			if (PeronWidget)
			{
				PeronWidget->AddToViewport();
			}
		}
		SequencePlayer->Play();
	}
}

void AStationSignal::DeleteSequence() {
	if (SequenceActor) {
		SequenceActor->Destroy();
	}
	SequenceActor = nullptr;
	SequencePlayer = nullptr;
	if (PeronWidget)
	{
		PeronWidget->RemoveFromParent();
		PeronWidget = nullptr;
	}
}


