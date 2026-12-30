// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "TrainMover.generated.h"

class AStationSignal;
class UTrackSwitchComponent;
class USplineComponent;
class ATrain;
class UTrainBoardingComponent;


UCLASS( ClassGroup=(Custom), meta=(BlueprintSpawnableComponent) )
class SONMAKAS_API UTrainMover : public UActorComponent
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, Category = "Tren", meta = (ClampMin = "0.0", Units = "cm/s"))
	float TrainSpeed = 5000.0f;
	// Saniyede ne kadar hizlanacagi (cm/s^2). Eski 'her karede 2.5' davranisi 60 FPS'te ~150'ye denk.
	UPROPERTY(EditAnywhere, Category = "Tren", meta = (ClampMin = "0.0"))
	float Hizlanma = 150.0f;

public:	
	// Sets default values for this component's properties
	UTrainMover();

protected:
	// Called when the game starts
	virtual void BeginPlay() override;

public:	
	// Called every frame
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
protected:
	float currentSpeed = 0;

private:

	bool bSinyalVar = false;
	TArray<AActor*> Sinyaller;
	UPROPERTY(EditInstanceOnly, Category = "Makas")
	TObjectPtr<AActor> MakasAktoru = nullptr;

	TObjectPtr<USplineComponent> YanHatSpline = nullptr;
	bool bYanYolSecili = false;
public:
	enum class ETrainMoveState : uint8
	{
		Move,
		Stop,
		Waiting
	};

	void SetYanHatSpline(USplineComponent* spline) { YanHatSpline = spline; }

private:
	ETrainMoveState  CurrentState = ETrainMoveState::Waiting;
	void MoveTrain(float DeltaTime);
	void MoveOnSpline(float DeltaTime);
	void StopTrain(float DeltaTime, AStationSignal* Signal);
	bool bAyrimaGirdi = false;
	float SplineMesafesi = 0.f; 
	FRotator TrenRotasyonu;
	FVector TrenYonu;
	FVector TrenKonumu;
	FVector SplineKonumu;
	ATrain* Train = nullptr;
	AStationSignal* signal;
	UTrainBoardingComponent* TBC;

public:
	ETrainMoveState  GetMoveState() const { return CurrentState; }
	void SetYanYolSecili(bool secili) { bYanYolSecili = secili; }
	bool IsYanyolSecili() { return bYanYolSecili; }
	AStationSignal* GetStationSignal() { return signal; }
	float GetCurrentSpeed() { return currentSpeed; }
	float GetHizlanma() { return Hizlanma; }
	USplineComponent* GetYanHatSpline() { return YanHatSpline; }
	float GetMaxSpeed() { return TrainSpeed; }
	
	


		
};
