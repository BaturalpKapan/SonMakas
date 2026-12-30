// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "TrackSwitchQTEWidget.generated.h"

class UTextBlock;
class UButton;
class UProgressBar;
class UTrackSwitchQTEComponent;


/**
 * 
 */
UCLASS()
class SONMAKAS_API UTrackSwitchQTEWidget : public UUserWidget
{
	GENERATED_BODY()
protected:
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> RemainingTimeouts;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Txt_DuzYol;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Txt_Ayrim;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UProgressBar> RemainingTimeProgressBar;
	
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> RemainingTime;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_DuzYol;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Ayrim;

	UFUNCTION()
	void HandleDuzYolClicked();

	UFUNCTION()
	void HandleAyrimClicked();

	virtual void NativeOnInitialized() override;

public:
	void SetButtonText(FText DuzYol, FText Ayrim);

	UPROPERTY()
	TObjectPtr<UTrackSwitchQTEComponent> QTEComponent = nullptr;
	void SetQTEComponent(UTrackSwitchQTEComponent* InComponent) { QTEComponent = InComponent; }
	void SetRemainingTime(float remainingTime);
	void SetProgressBar(float remainingTime);
	void SetRemainingTimeouts(int32 remainingTimeouts, int32 maxCount);
};
