// Fill out your copyright notice in the Description page of Project Settings.


#include "Trains/TrainBoardingComponent.h"
#include "Blueprint/UserWidget.h"
#include <Station/StationSignal.h>
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
class UCapsuleComponent;
// Sets default values for this component's properties
UTrainBoardingComponent::UTrainBoardingComponent()
{
	// Set this component to be initialized when the game starts, and to be ticked every frame.  You can turn these features
	// off to improve performance if you don't need them.
	PrimaryComponentTick.bCanEverTick = true;

	// ...
}


// Called when the game starts
void UTrainBoardingComponent::BeginPlay()
{
	Super::BeginPlay();
	Capsule = GetOwner()->FindComponentByClass<UCapsuleComponent>();
	if (Capsule) {
		Capsule->OnComponentBeginOverlap.AddDynamic(this, &UTrainBoardingComponent::OnCapsuleBeginOverlap);
	}
	TM = GetOwner()->FindComponentByClass<UTrainMover>();
	LastPositionComponent = GetOwner()->FindComponentByTag<USceneComponent>(TEXT("PlayerStand"));
	if (LastPositionComponent) {
		LastPosition = LastPositionComponent->GetComponentLocation();
	}
	// ...
	
}


// Called every frame
void UTrainBoardingComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	if (bYuruyor && YuruyenPawn && Boarding) {
		YurumeAlpha = FMath::Clamp(YurumeAlpha + DeltaTime / YurumeSuresi, 0.f, 1.f);
		YuruyenPawn->SetActorLocation(FMath::Lerp(BaslangicKonum, HedefKonum, YurumeAlpha));
		if (YurumeAlpha >= 1.f) {
			bYuruyor = false;
			YuruyenPawn->SetActorHiddenInGame(true);
			YuruyenPawn->SetActorLocation(HedefKonum);
			YurumeAlpha = 0.f;
			YuruyenPawn->AttachToActor(GetOwner(), FAttachmentTransformRules::KeepWorldTransform);
			CameraInPosition = true;
			if (APlayerController* PC = Cast<APlayerController>(YuruyenPawn->GetController())) {
				PC->SetViewTargetWithBlend(GetOwner(), 0.75f);
			}
			if (TM && TM->GetStationSignal()) {
				TM->GetStationSignal()->SetSignalState(AStationSignal::ESignalStationState::Green);
			}
			Boarding = false;
		}
	}
	else if (bYuruyor && YuruyenPawn && Leaving) {
		YurumeAlpha = FMath::Clamp(YurumeAlpha + DeltaTime / YurumeSuresi, 0.f, 1.f);
		YuruyenPawn->SetActorLocation(FMath::Lerp(BaslangicKonum, HedefKonum, YurumeAlpha));
		if (YurumeAlpha >= 1.f) {
			bYuruyor = false;
			YuruyenPawn->SetActorLocation(HedefKonum);
			YurumeAlpha = 0.f;
			YuruyenPawn->DetachFromActor(FDetachmentTransformRules::KeepWorldTransform);
			CameraInPosition = true;
			YuruyenPawn->SetActorEnableCollision(true);
			if (ACharacter* Karakter = Cast<ACharacter>(YuruyenPawn)) {
				Karakter->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
			}
			if (APlayerController* PC = Cast<APlayerController>(YuruyenPawn->GetController())) {
				YuruyenPawn->EnableInput(PC);
			}
			Leaving = false;
			YuruyenPawn = nullptr;
		}
	}
	// ...
}

void UTrainBoardingComponent::OnCapsuleBeginOverlap(UPrimitiveComponent* OverlappedComp, AActor* OtherActor,
	UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult) {
	
	
	if (!TM) return;
	AStationSignal* StationSignal = TM->GetStationSignal();
	if (!StationSignal) return;

	BoardingMarker = StationSignal->FindComponentByClass<UBoardingMarkerComponent>();
	if (BoardingMarker) {
		BoardingMarker->HideBoardingMarker();
	}
	AStationSignal::ESignalStationState SignalState = StationSignal->GetSignalState();
	if (SignalState != AStationSignal::ESignalStationState::WaitingForPlayer) {
		return;
	}

	APawn* Pawn = Cast<APawn>(OtherActor);
	USceneComponent* Nokta = GetOwner()->FindComponentByTag<USceneComponent>(TEXT("PlayerWalk"));
	if (!Nokta) return;
	FVector LocationToWalk = Nokta->GetComponentLocation();

	if (Pawn && Pawn->IsPlayerControlled()) {
		FRotator Rotator(0.f, 150.f, 0.f);

		Pawn->SetActorEnableCollision(false);
		if (ACharacter* Karakter = Cast<ACharacter>(Pawn)) {
			Karakter->GetCharacterMovement()->SetMovementMode(MOVE_None);
		}
		Pawn->SetActorRotation(Rotator);
		YuruyenPawn = Pawn;
		BaslangicKonum = Pawn->GetActorLocation();
		HedefKonum = LocationToWalk;
		HedefKonum.Z = BaslangicKonum.Z;   
		YurumeAlpha = 0.f;
		bYuruyor = true;
		Boarding = true;
		Leaving = false;
		StationSignal->RemoveWidget();
		
		if (APlayerController* PC = Cast<APlayerController>(Pawn->GetController())) Pawn->DisableInput(PC);
	}
}

void UTrainBoardingComponent::LeaveTheTrain() {

	if (!TM) return;
	AStationSignal* StationSignal = TM->GetStationSignal();
	if (!StationSignal) return;
	USceneComponent* LeavingPoint = StationSignal->FindComponentByTag<USceneComponent>(TEXT("TrainLeavingPoint"));
	if (!LeavingPoint) return;
	FVector LocationToWalk = LeavingPoint->GetComponentLocation();
	if (YuruyenPawn && YuruyenPawn->IsPlayerControlled()) {
		FRotator Rotator(0.f, -150.f, 0.f);

		YuruyenPawn->SetActorEnableCollision(false);
		if (ACharacter* Karakter = Cast<ACharacter>(YuruyenPawn)) {
			Karakter->GetCharacterMovement()->SetMovementMode(MOVE_None);
		}
		YuruyenPawn->SetActorRotation(Rotator);
		BaslangicKonum = YuruyenPawn->GetActorLocation();
		HedefKonum = LocationToWalk;
		HedefKonum.Z = BaslangicKonum.Z;
		YurumeAlpha = 0.f;
		bYuruyor = true;
		Leaving = true;
		Boarding = false;
		if (APlayerController* PC = Cast<APlayerController>(YuruyenPawn->GetController())) {
			PC->SetViewTargetWithBlend(YuruyenPawn, 0.75f);
			YuruyenPawn->DisableInput(PC);
		}
		YuruyenPawn->SetActorHiddenInGame(false);
	}

}

