// Fill out your copyright notice in the Description page of Project Settings.


#include "Railway/Detection/TrainDetectionComponent.h"
#include "Trains/Train.h"
#include "Trains/TrainMover.h"
#include "Components/SplineComponent.h"
#include "Railway/Switches/TrackSwitchComponent.h"
#include  "Trains/SlowMotionComponent.h"
#include <Railway/QTE/TrackSwitchQTEComponent.h>


class UTrackSwitchComponent;

// Sets default values for this component's properties
UTrainDetectionComponent::UTrainDetectionComponent()
{
	// Set this component to be initialized when the game starts, and to be ticked every frame.  You can turn these features
	// off to improve performance if you don't need them.
	PrimaryComponentTick.bCanEverTick = true;

	// ...
}


// Called when the game starts
void UTrainDetectionComponent::BeginPlay()
{
	Super::BeginPlay();
	TrainDetectionArea = GetOwner()->FindComponentByClass<UBoxComponent>();
	SplineComponent = GetOwner()->FindComponentByClass<USplineComponent>();
	TrackSwitchComponent = GetOwner()->FindComponentByClass<UTrackSwitchComponent>();
	QTEComponent = GetOwner()->FindComponentByClass<UTrackSwitchQTEComponent>();


	// ...
	
}


// Called every frame
void UTrainDetectionComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	bool bTrainWaiting = false;
	TArray<AActor*> OverlappedActors;
	if (!TrainDetectionArea || !SplineComponent || (!bAutomaticRoute && !TrackSwitchComponent)) {
		return;
	}
	TrainDetectionArea->GetOverlappingActors(OverlappedActors);

	for (AActor* OverlappedActor : OverlappedActors) {
		ATrain* Train = Cast<ATrain>(OverlappedActor);

		if (!Train || Train->GetTrainState() == ATrain::ETrainState::InSpline) {
			continue;
		}

		UTrainMover* TrainMoverOfTrain = Train->FindComponentByClass<UTrainMover>();
		if (!TrainMoverOfTrain) continue;
		const FVector Entry = SplineComponent->GetLocationAtSplinePoint(0, ESplineCoordinateSpace::World);
		const FVector Direction = SplineComponent->GetDirectionAtSplinePoint(0, ESplineCoordinateSpace::World);
		// A merge or nearby return must not capture a train travelling away from this entry.
		if (FVector::DotProduct(Train->GetActorForwardVector(), Direction) < 0.5f ||
			FVector::DotProduct(Train->GetActorLocation() - Entry, Direction) > 0.f) continue;
		Train->SetIsSplineClose(true);
		TrainMoverOfTrain->SetYanHatSpline(SplineComponent);
		TrainMoverOfTrain->SetYanYolSecili(bAutomaticRoute || TrackSwitchComponent->IsYanYolSecili());
		if (!bAutomaticRoute && QTEComponent) QTEComponent->StartQTE(Train->FindComponentByClass<USlowMotionComponent>());
		bTrainWaiting = true;
		if (GEngine)
		{
			GEngine->AddOnScreenDebugMessage(1, 1.0f, FColor::Green,
				FString::Printf(TEXT("YanHatSpline ve issplineclose atamaları yapılıyor")));
		}
	}
	if (!bTrainWaiting && QTEComponent && QTEComponent->GetQTEState() == UTrackSwitchQTEComponent::EQTEState::Completed){
		QTEComponent->ResetQTE();
	}

	// ...
}

