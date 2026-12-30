// Fill out your copyright notice in the Description page of Project Settings.


#include "Trains/SlowMotionComponent.h"
#include <Trains/TrainMover.h>
#include "Components/SplineComponent.h"
#include <Kismet/GameplayStatics.h>



// Sets default values for this component's properties
USlowMotionComponent::USlowMotionComponent()
{
	// Set this component to be initialized when the game starts, and to be ticked every frame.  You can turn these features
	// off to improve performance if you don't need them.
	PrimaryComponentTick.bCanEverTick = true;

	// ...
}


// Called when the game starts
void USlowMotionComponent::BeginPlay()
{
	Super::BeginPlay();

	// ...
	
}


// Called every frame
void USlowMotionComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	// ...
}

float USlowMotionComponent::CalculateTimeToSwitch() {
	UTrainMover* Mover = GetOwner()->FindComponentByClass<UTrainMover>();
	if (!Mover) return 0.f;
	USplineComponent* YanHatSpline = Mover->GetYanHatSpline();
	if (!YanHatSpline) return 0.f;
	currentSpeed = Mover->GetCurrentSpeed();
	MaxSpeed = Mover->GetMaxSpeed();
	Hizlanma = Mover->GetHizlanma();
	SplineKonumu = YanHatSpline->GetLocationAtSplinePoint(0, ESplineCoordinateSpace::World);
	TrenKonumu = GetOwner()->GetActorLocation();
	TrenYonu = GetOwner()->GetActorForwardVector();
	TrenYonu.Z = 0.f;
	TrenYonu.Normalize();

	const float DistanceBtwnSplineTrain = FVector::DotProduct(SplineKonumu - TrenKonumu, TrenYonu);
	float TimeToMaxSpeed = (MaxSpeed - currentSpeed) / Hizlanma;
	if (TimeToMaxSpeed < 4.0f) {
		float remainingDistance = DistanceBtwnSplineTrain - (((MaxSpeed + currentSpeed) / 2) * TimeToMaxSpeed);
		if (remainingDistance >= 0) {
			float remainingTime = remainingDistance / MaxSpeed;
			return remainingTime + TimeToMaxSpeed;
		}
		else{
			Time = (-currentSpeed + FMath::Sqrt(currentSpeed * currentSpeed + 2 * Hizlanma * DistanceBtwnSplineTrain)) / Hizlanma;
			return Time;
		}
	}
	else {
		Time = (-currentSpeed + FMath::Sqrt(currentSpeed * currentSpeed + 2 * Hizlanma * DistanceBtwnSplineTrain)) / Hizlanma;
		return Time;
	}
	
}

void USlowMotionComponent::StartSlowMotion(){
	if (bSlowMotionAktif) {
		return;
	}
	float TotalTime = CalculateTimeToSwitch();
	float d = TotalTime / 4.5;
	float Oran = FMath::Clamp(TotalTime/ 4.5f, 0.05f, 1.f);
	UGameplayStatics::SetGlobalTimeDilation(GetWorld(), Oran);
	bSlowMotionAktif = true;
}

void USlowMotionComponent::EndSlowMotion() {
	if (!bSlowMotionAktif) {
		return;
	}
	UGameplayStatics::SetGlobalTimeDilation(GetWorld(), 1.0f);
	bSlowMotionAktif = false;
}
