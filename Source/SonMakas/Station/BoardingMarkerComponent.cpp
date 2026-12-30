// Fill out your copyright notice in the Description page of Project Settings.


#include "Station/BoardingMarkerComponent.h"
#include "Components/StaticMeshComponent.h"
// Sets default values for this component's properties
UBoardingMarkerComponent::UBoardingMarkerComponent()
{
	// Set this component to be initialized when the game starts, and to be ticked every frame.  You can turn these features
	// off to improve performance if you don't need them.
	PrimaryComponentTick.bCanEverTick = true;

	// ...
}


// Called when the game starts
void UBoardingMarkerComponent::BeginPlay()
{
	Super::BeginPlay();
	StationSignal = Cast<AStationSignal>(GetOwner());
	BoardingMarker = GetOwner()->FindComponentByTag<UStaticMeshComponent>(TEXT("BoardingMarker"));
	HideBoardingMarker();
	// ...
	
}


// Called every frame
void UBoardingMarkerComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	// ...
}

void UBoardingMarkerComponent::ShowBoardingMarker() {
	if (BoardingMarker) {
		BoardingMarker->SetHiddenInGame(false);
	}
}

void UBoardingMarkerComponent::HideBoardingMarker() {
	if (BoardingMarker) {
		BoardingMarker->SetHiddenInGame(true);
	}
}
