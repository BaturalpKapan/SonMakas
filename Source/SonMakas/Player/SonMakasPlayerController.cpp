// Copyright Epic Games, Inc. All Rights Reserved.

#include "Player/SonMakasPlayerController.h"
#include "GameFramework/Pawn.h"
#include "Blueprint/AIBlueprintHelperLibrary.h"
#include "NiagaraSystem.h"
#include "NiagaraFunctionLibrary.h"
#include "Player/SonMakasCharacter.h"
#include "Engine/World.h"
#include "EnhancedInputComponent.h"
#include "Navigation/PathFollowingComponent.h"
#include "InputActionValue.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/LocalPlayer.h"
#include "Core/SonMakas.h"
#include "UI/PauseMenuWidget.h"
#include "Blueprint/UserWidget.h"
#include "Engine/Engine.h"
#include "HAL/IConsoleManager.h"
#include "Game/SonMakasGameUserSettings.h"

ASonMakasPlayerController::ASonMakasPlayerController()
{
	bIsTouch = false;
	bMoveToMouseCursor = false;

	// create the path following comp
	PathFollowingComponent = CreateDefaultSubobject<UPathFollowingComponent>(TEXT("Path Following Component"));

	// configure the controller
	bShowMouseCursor = true;
	DefaultMouseCursor = EMouseCursor::Default;
	CachedDestination = FVector::ZeroVector;
	FollowTime = 0.f;
}

void ASonMakasPlayerController::BeginPlay()
{
	Super::BeginPlay();
	//Brightness Ayar Yükleme
	GEngine->DisplayGamma = USonMakasGameUserSettings::Get()->GetBrigtness();

	Volume = GetWorld()->SpawnActor<APostProcessVolume>();
	Volume->bUnbound = true;
	//Contrast Ayar Yükleme
	Volume->Settings.bOverride_ColorContrast = true;
	Volume->Settings.ColorContrast = FVector4(USonMakasGameUserSettings::Get()->GetContrast(), 
	USonMakasGameUserSettings::Get()->GetContrast(), USonMakasGameUserSettings::Get()->GetContrast());
	if (USonMakasGameUserSettings::Get()->GetBloomEnabled()) {
		// Bloom açık: volume bloom'a karışmasın, oyunun normal bloom'u kalsın
		Volume->Settings.bOverride_BloomIntensity = false;
	}
	else {
		// Bloom kapalı: volume bloom'u ele alsın ve şiddetini 0 yapsın
		Volume->Settings.bOverride_BloomIntensity = true;
		Volume->Settings.BloomIntensity = 0.f;
	}
	IConsoleVariable* CVar = IConsoleManager::Get().FindConsoleVariable(TEXT("r.RayTracing.Enable"));
	if (CVar) CVar->Set(USonMakasGameUserSettings::Get()->IsRayTracingEnabled() ? 1 : 0, ECVF_SetByCode);

	IConsoleVariable* CVarMB = IConsoleManager::Get().FindConsoleVariable(TEXT("r.MotionBlur.Amount"));
	if (CVarMB) CVarMB->Set(USonMakasGameUserSettings::Get()->GetMotionBlur() / 100, ECVF_SetByCode);
}

void ASonMakasPlayerController::SetupInputComponent()
{
	// set up gameplay key bindings
	Super::SetupInputComponent();

	// Only set up input on local player controllers
	if (IsLocalPlayerController())
	{
		// Add Input Mapping Context
		if (UEnhancedInputLocalPlayerSubsystem* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer()))
		{
			Subsystem->AddMappingContext(DefaultMappingContext, 0);
		}

		// Set up action bindings
		if (UEnhancedInputComponent* EnhancedInputComponent = Cast<UEnhancedInputComponent>(InputComponent))
		{
			// Setup mouse input events
			EnhancedInputComponent->BindAction(SetDestinationClickAction, ETriggerEvent::Started, this, &ASonMakasPlayerController::OnInputStarted);
			EnhancedInputComponent->BindAction(SetDestinationClickAction, ETriggerEvent::Triggered, this, &ASonMakasPlayerController::OnSetDestinationTriggered);
			EnhancedInputComponent->BindAction(SetDestinationClickAction, ETriggerEvent::Completed, this, &ASonMakasPlayerController::OnSetDestinationReleased);
			EnhancedInputComponent->BindAction(SetDestinationClickAction, ETriggerEvent::Canceled, this, &ASonMakasPlayerController::OnSetDestinationReleased);

			// Setup touch input events
			EnhancedInputComponent->BindAction(SetDestinationTouchAction, ETriggerEvent::Started, this, &ASonMakasPlayerController::OnInputStarted);
			EnhancedInputComponent->BindAction(SetDestinationTouchAction, ETriggerEvent::Triggered, this, &ASonMakasPlayerController::OnTouchTriggered);
			EnhancedInputComponent->BindAction(SetDestinationTouchAction, ETriggerEvent::Completed, this, &ASonMakasPlayerController::OnTouchReleased);
			EnhancedInputComponent->BindAction(SetDestinationTouchAction, ETriggerEvent::Canceled, this, &ASonMakasPlayerController::OnTouchReleased);

			EnhancedInputComponent->BindAction(PauseAction, ETriggerEvent::Started, this, &ASonMakasPlayerController::OnPausePressed);
		}
		else
		{
			UE_LOG(LogSonMakas, Error, TEXT("'%s' Failed to find an Enhanced Input Component! This template is built to use the Enhanced Input system. If you intend to use the legacy system, then you will need to update this C++ file."), *GetNameSafe(this));
		}
	}
}

void ASonMakasPlayerController::OnInputStarted()
{
	StopMovement();

	// Update the move destination to wherever the cursor is pointing at
	UpdateCachedDestination();
}

void ASonMakasPlayerController::OnSetDestinationTriggered()
{
	// We flag that the input is being pressed
	FollowTime += GetWorld()->GetDeltaSeconds();
	
	// Update the move destination to wherever the cursor is pointing at
	UpdateCachedDestination();
	
	// Move towards mouse pointer or touch
	APawn* ControlledPawn = GetPawn();
	if (ControlledPawn != nullptr)
	{
		FVector WorldDirection = (CachedDestination - ControlledPawn->GetActorLocation()).GetSafeNormal();
		ControlledPawn->AddMovementInput(WorldDirection, 1.0, false);
	}
}

void ASonMakasPlayerController::OnSetDestinationReleased()
{
	// If it was a short press
	if (FollowTime <= ShortPressThreshold)
	{
		// We move there and spawn some particles
		UAIBlueprintHelperLibrary::SimpleMoveToLocation(this, CachedDestination);
		UNiagaraFunctionLibrary::SpawnSystemAtLocation(this, FXCursor, CachedDestination, FRotator::ZeroRotator, FVector(1.f, 1.f, 1.f), true, true, ENCPoolMethod::None, true);
	}

	FollowTime = 0.f;
}

// Triggered every frame when the input is held down
void ASonMakasPlayerController::OnTouchTriggered()
{
	bIsTouch = true;
	OnSetDestinationTriggered();
}

void ASonMakasPlayerController::OnTouchReleased()
{
	bIsTouch = false;
	OnSetDestinationReleased();
}

void ASonMakasPlayerController::UpdateCachedDestination()
{
	// We look for the location in the world where the player has pressed the input
	FHitResult Hit;
	bool bHitSuccessful = false;
	if (bIsTouch)
	{
		bHitSuccessful = GetHitResultUnderFinger(ETouchIndex::Touch1, ECollisionChannel::ECC_Visibility, true, Hit);
	}
	else
	{
		bHitSuccessful = GetHitResultUnderCursor(ECollisionChannel::ECC_Visibility, true, Hit);
	}

	// If we hit a surface, cache the location
	if (bHitSuccessful)
	{
		CachedDestination = Hit.Location;
	}
}

void ASonMakasPlayerController::OnPausePressed() {
	switch (GameState)
	{
		case EMenuState::Playing:  
			if (PauseMenuClass)
			{
				PauseMenu = CreateWidget<UPauseMenuWidget>(GetWorld(), PauseMenuClass);
				if (PauseMenu)
				{
					PauseMenu->AddToViewport();
					SetPause(true);
					GameState = EMenuState::PauseScreen;
				}
			}
			break;
		case EMenuState::PauseScreen:
			if (IsPaused()) {
				SetPause(false);
				PauseMenu->RemoveFromParent();
				GameState = EMenuState::Playing;
			}
			break;
		case EMenuState::Settings: 
			PauseMenu->EndHDRCalibration();
			PauseMenu->TurnBackToPauseScreen();
			GameState = EMenuState::PauseScreen;
			break;

		case EMenuState::Controls: 
			PauseMenu->TurnBackToPauseScreen();
			GameState = EMenuState::PauseScreen;
			break;
	}
}
