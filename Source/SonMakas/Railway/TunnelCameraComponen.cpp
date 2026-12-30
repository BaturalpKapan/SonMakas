// Fill out your copyright notice in the Description page of Project Settings.


#include "Railway/TunnelCameraComponen.h"
#include "GameFramework/SpringArmComponent.h"

// Sets default values for this component's properties
UTunnelCameraComponen::UTunnelCameraComponen()
{
	// Set this component to be initialized when the game starts, and to be ticked every frame.  You can turn these features
	// off to improve performance if you don't need them.
	PrimaryComponentTick.bCanEverTick = true;

	// ...
}


// Called when the game starts
void UTunnelCameraComponen::BeginPlay()
{
	Super::BeginPlay();
	boxComponent = GetOwner()->FindComponentByClass<UBoxComponent>();
	// Aktor seviyesinde: trenin ilk parcasi girince bir kez, son parcasi cikinca bir kez calisir.
	GetOwner()->OnActorBeginOverlap.AddDynamic(this, &UTunnelCameraComponen::CameraDown);
	GetOwner()->OnActorEndOverlap.AddDynamic(this, &UTunnelCameraComponen::CameraUp);

	// ...
	
}


// Called every frame
void UTunnelCameraComponen::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	if (bCameraDown || bCameraUp) {
		FRotator rot = springArm->GetRelativeRotation();
		rot.Pitch = FMath::FInterpTo(rot.Pitch, NewRot.Pitch, DeltaTime, 3.f);
		springArm->SetRelativeRotation(rot);
		springArm->TargetArmLength = FMath::FInterpTo(springArm->TargetArmLength, TargetLength, DeltaTime, 3.f);
		if (FMath::IsNearlyEqual(rot.Pitch, NewRot.Pitch, 0.1f) &&
			FMath::IsNearlyEqual(springArm->TargetArmLength, TargetLength, 1.f))
		{
			bCameraDown = false;
			bCameraUp = false;
		}
	}
	// ...
}

void UTunnelCameraComponen::CameraDown(AActor* OverlappedActor, AActor* OtherActor) {

	Train = Cast<ATrain>(OtherActor);
	if (!Train) {
		return;
	}
	springArm = Train->FindComponentByClass<USpringArmComponent>();
	camera = Train->FindComponentByClass<UCameraComponent>();
	OldRotation = springArm->GetRelativeRotation();   
	NewRot = OldRotation;                 
	NewRot.Pitch = -5.f;                            
	OldLength = springArm->TargetArmLength;
	TargetLength =  2 * OldLength / 3;
	bCameraDown = true;
}

void UTunnelCameraComponen::CameraUp(AActor* OverlappedActor, AActor* OtherActor) {
		
	Train = Cast<ATrain>(OtherActor);
	if (!Train) {
		return;
	}
	springArm = Train->FindComponentByClass<USpringArmComponent>();
	camera = Train->FindComponentByClass<UCameraComponent>();
	NewRot.Pitch = OldRotation.Pitch;
	TargetLength = OldLength;
	bCameraUp = true;
}

