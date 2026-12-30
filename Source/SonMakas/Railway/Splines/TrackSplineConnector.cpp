#include "Railway/Splines/TrackSplineConnector.h"

#include "Components/BoxComponent.h"
#include "Components/SceneComponent.h"
#include "Components/SplineComponent.h"
#include "Railway/Detection/TrainDetectionComponent.h"

ATrackSplineConnector::ATrackSplineConnector()
{
	PrimaryActorTick.bCanEverTick = false;
	SceneRoot = CreateDefaultSubobject<USceneComponent>(TEXT("SceneRoot"));
	SetRootComponent(SceneRoot);

	RouteSpline = CreateDefaultSubobject<USplineComponent>(TEXT("RouteSpline"));
	RouteSpline->SetupAttachment(SceneRoot);
	RouteSpline->ReparamStepsPerSegment = 32;

	ApproachArea = CreateDefaultSubobject<UBoxComponent>(TEXT("ApproachArea"));
	ApproachArea->SetupAttachment(SceneRoot);
	ApproachArea->SetBoxExtent(FVector(1750.f, 240.f, 300.f));
	ApproachArea->SetRelativeLocation(FVector(-1800.f, 0.f, 250.f));
	ApproachArea->SetCollisionProfileName(TEXT("OverlapAllDynamic"));
	ApproachArea->SetGenerateOverlapEvents(true);

	TrainDetection = CreateDefaultSubobject<UTrainDetectionComponent>(TEXT("TrainDetection"));
	TrainDetection->bAutomaticRoute = true;
}
