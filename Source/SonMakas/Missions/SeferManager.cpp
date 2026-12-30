// Fill out your copyright notice in the Description page of Project Settings.


#include "Missions/SeferManager.h"
#include "Trains/TrainMover.h"

// Sets default values for this component's properties
USeferManager::USeferManager()
{
	// Set this component to be initialized when the game starts, and to be ticked every frame.  You can turn these features
	// off to improve performance if you don't need them.
	PrimaryComponentTick.bCanEverTick = true;

	// ...
}


// Called when the game starts
void USeferManager::BeginPlay()
{
	Super::BeginPlay();

	// ...
	
}


// Called every frame
void USeferManager::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	//UTrainMover::ETrainMoveState  GetMoveState() const { return CurrentState; }
	UTrainMover* TrainMover = GetOwner()->FindComponentByClass<UTrainMover>();
	UTrainMover::ETrainMoveState State = TrainMover->GetMoveState();
	if (State == UTrainMover::ETrainMoveState::Move) {
		trainMove = true;
	}else if (State == UTrainMover::ETrainMoveState::Stop) {
		trainStop = true;
	}
	else if (State == UTrainMover::ETrainMoveState::Waiting) {
		trainWaiting = true;
	}if (trainMove && trainStop && trainWaiting) {
		seferCounter++;
		trainMove = false;
		trainStop = false;	
		trainWaiting = false;
	}
}

