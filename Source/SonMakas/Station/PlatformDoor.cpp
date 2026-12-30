// Fill out your copyright notice in the Description page of Project Settings.


#include "Station/PlatformDoor.h"
#include "Engine/TargetPoint.h"
#include "Components/BoxComponent.h"



// Sets default values for this component's properties
UPlatformDoor::UPlatformDoor()
{
	// Set this component to be initialized when the game starts, and to be ticked every frame.  You can turn these features
	// off to improve performance if you don't need them.
	PrimaryComponentTick.bCanEverTick = true;


	// ...
}


// Called when the game starts
void UPlatformDoor::BeginPlay()
{
	Super::BeginPlay();
	if (!HedefNokta) return;
	HedefKonum = HedefNokta->GetActorLocation();

	InteractionArea = GetOwner()->FindComponentByClass<UBoxComponent>();
	if (!InteractionArea) return;

	Controller = GetWorld()->GetFirstPlayerController();


	// ...
	
}


// Called every frame
void UPlatformDoor::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	if (!InteractionArea || !HedefNokta) return;
	TArray<AActor*> overlappedActors;
	InteractionArea->GetOverlappingActors(overlappedActors);

	for (AActor* overlappedObject : overlappedActors) {
		APawn* Pawn = Cast<APawn>(overlappedObject);
		if (Pawn && Pawn->IsPlayerControlled()) {
			if (Controller && Controller->WasInputKeyJustPressed(EKeys::E)) {
				Pawn->SetActorLocation(HedefKonum);
				break;
			}
		}
	} // ...
}

