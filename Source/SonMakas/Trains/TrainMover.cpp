// Fill out your copyright notice in the Description page of Project Settings.


#include "Trains/TrainMover.h"
#include "Components/BoxComponent.h"
#include "Station/StationSignal.h"
#include "Railway/Switches/TrackSwitchComponent.h"
#include "Components/SplineComponent.h"
#include "Trains/Train.h"
#include "Trains/TrainBoardingComponent.h"

// Sets default values for this component's properties
UTrainMover::UTrainMover()
{
	// Set this component to be initialized when the game starts, and to be ticked every frame.  You can turn these features
	// off to improve performance if you don't need them.
	PrimaryComponentTick.bCanEverTick = true;

	// ...
}


// Called when the game starts
void UTrainMover::BeginPlay()
{
	Super::BeginPlay();
	TrenRotasyonu = GetOwner()->GetActorRotation();
	Train = Cast<ATrain>(GetOwner());
	


}
	// ...
	



// Called every frame
void UTrainMover::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	UBoxComponent* InteractionArea = GetOwner()->FindComponentByClass<UBoxComponent>();
	if (!InteractionArea) return;
	InteractionArea->GetOverlappingActors(Sinyaller, AStationSignal::StaticClass());


	bSinyalVar = !Sinyaller.IsEmpty();
	signal = nullptr;
	if (bSinyalVar) {
		signal = CastChecked<AStationSignal>(Sinyaller[0]);
		AStationSignal::ESignalStationState State = signal->GetSignalState();

		if (State == AStationSignal::ESignalStationState::Red) {
			if (CurrentState != ETrainMoveState::Waiting) {
				CurrentState = ETrainMoveState::Stop;
			}
			
		}
		else if (State == AStationSignal::ESignalStationState::Green) {
			//Move Train
			CurrentState = ETrainMoveState::Move;

		}


		// ...
	}
	if (CurrentState == ETrainMoveState::Move ) {
		MoveTrain(DeltaTime);
	}
	else if (CurrentState == ETrainMoveState::Stop) {
		StopTrain(DeltaTime, signal);
	}
	if (GEngine)
	{
		GEngine->AddOnScreenDebugMessage(1, 1.0f, FColor::Green,
			FString::Printf(TEXT("Tren hizi: %.1f km/h"), currentSpeed * 0.036f));
	}
}

void UTrainMover::MoveTrain(float DeltaTime) {
	currentSpeed = FMath::Min(currentSpeed + Hizlanma * DeltaTime, TrainSpeed);
	
	TrenYonu = GetOwner()->GetActorForwardVector();
	TrenYonu.Z = 0.f;
	TrenYonu.Normalize();
	

	if (YanHatSpline) {
		SplineKonumu = YanHatSpline->GetLocationAtSplinePoint(0, ESplineCoordinateSpace::World);
	}
	TrenKonumu = Train->GetActorLocation();

	const float IlkDotProduct = FVector::DotProduct(SplineKonumu - TrenKonumu, TrenYonu);

	const FVector SonrakiKonum =
		TrenKonumu + TrenYonu * currentSpeed * DeltaTime;

	const float SecondDotProduct = FVector::DotProduct(SplineKonumu - SonrakiKonum, TrenYonu);


	//Tren spline a girdiği ilk an/frame
	if (YanHatSpline && IlkDotProduct >= 0 && SecondDotProduct <= 0 && !bAyrimaGirdi && bYanYolSecili) {

		SplineMesafesi = -SecondDotProduct;
		const FVector Konum = YanHatSpline->GetLocationAtDistanceAlongSpline(
			SplineMesafesi, ESplineCoordinateSpace::World);
		const FRotator Rotasyon = YanHatSpline->GetRotationAtDistanceAlongSpline(
			SplineMesafesi, ESplineCoordinateSpace::World);
		GetOwner()->SetActorLocation(Konum);
		GetOwner()->SetActorRotation(Rotasyon);
		bAyrimaGirdi = true;
	}
	//
	else if (bAyrimaGirdi && YanHatSpline && bYanYolSecili) {
		MoveOnSpline(DeltaTime);
		return;
	}
	//Tren Spline a girmezse
	else {
		GetOwner()->AddActorWorldOffset(TrenYonu * currentSpeed * DeltaTime);
	}
	
}
void UTrainMover::MoveOnSpline(float DeltaTime)
{
		

		if (Train && Train->GetTrainState() != ATrain::ETrainState::InSpline)
		{
		Train->SetTrainState(ATrain::ETrainState::InSpline);
		}
		SplineMesafesi += currentSpeed * DeltaTime;

	

		FVector Konum = YanHatSpline->GetLocationAtDistanceAlongSpline(
			SplineMesafesi, ESplineCoordinateSpace::World);
		const FRotator Rotasyon = YanHatSpline->GetRotationAtDistanceAlongSpline(
			SplineMesafesi, ESplineCoordinateSpace::World);
		TrenRotasyonu = GetOwner()->GetActorRotation();
		TrenRotasyonu.Yaw = Rotasyon.Yaw;

		GetOwner()->SetActorRotation(TrenRotasyonu);
		Konum.Z = -6.599802;
		GetOwner()->SetActorLocation(Konum);
		if (SplineMesafesi >= YanHatSpline->GetSplineLength()) {
			bAyrimaGirdi = false;
			YanHatSpline = nullptr;
			Train->SetTrainState(ATrain::ETrainState::Free);
			return;
		}

}

void UTrainMover::StopTrain(float DeltaTime, AStationSignal* Signal) {
	if (!Signal) return;
	Signal->PlaySequence();
	if (currentSpeed == 0.f) {
		CurrentState = ETrainMoveState::Waiting;
		TBC = GetOwner()->FindComponentByClass<UTrainBoardingComponent>();
		if (TBC) {
			TBC->LeaveTheTrain();
		}
		return;
	}
	FVector StationLampLocation = Signal->GetActorLocation();
	USceneComponent* StoppingPoint = GetOwner()->FindComponentByTag<USceneComponent>(TEXT("StoppingPoint"));
	float Distance = FVector::DotProduct(StationLampLocation - StoppingPoint->GetComponentLocation(), TrenYonu);
	if (Distance <= currentSpeed * DeltaTime || currentSpeed <= 0.5f) {
		currentSpeed = 0.f;
		return;
	}
	float StoppingTime = (Distance / currentSpeed);
	currentSpeed -= (currentSpeed / StoppingTime)* DeltaTime ;

	GetOwner()->AddActorWorldOffset(TrenYonu * currentSpeed * DeltaTime);
	
	

}


