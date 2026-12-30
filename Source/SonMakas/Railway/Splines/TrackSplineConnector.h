#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TrackSplineConnector.generated.h"

class UBoxComponent;
class USceneComponent;
class USplineComponent;
class UTrainDetectionComponent;

/** A single-route rail connector. Supplies a spline to the existing TrainMover; never requests a QTE. */
UCLASS()
class SONMAKAS_API ATrackSplineConnector : public AActor
{
	GENERATED_BODY()

public:
	ATrackSplineConnector();

private:
	UPROPERTY(VisibleAnywhere, Category = "Railway")
	TObjectPtr<USceneComponent> SceneRoot;

	UPROPERTY(VisibleAnywhere, Category = "Railway")
	TObjectPtr<USplineComponent> RouteSpline;

	UPROPERTY(VisibleAnywhere, Category = "Railway")
	TObjectPtr<UBoxComponent> ApproachArea;

	UPROPERTY(VisibleAnywhere, Category = "Railway")
	TObjectPtr<UTrainDetectionComponent> TrainDetection;
};
