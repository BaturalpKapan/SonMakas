// Fill out your copyright notice in the Description page of Project Settings.


#include "UI/TrackSwitchQTEWidget.h"
#include "Components/TextBlock.h"
#include "Components/Button.h"
#include "Engine/Engine.h"       
#include "Railway/QTE/TrackSwitchQTEComponent.h"
#include "Components/ProgressBar.h"

void UTrackSwitchQTEWidget::NativeOnInitialized()
{
	Super::NativeOnInitialized();
	if (Btn_DuzYol) Btn_DuzYol->OnClicked.AddDynamic(this, &UTrackSwitchQTEWidget::HandleDuzYolClicked);
	if (Btn_Ayrim) Btn_Ayrim->OnClicked.AddDynamic(this, &UTrackSwitchQTEWidget::HandleAyrimClicked);
}	

void UTrackSwitchQTEWidget::HandleDuzYolClicked() {
	if (QTEComponent) QTEComponent->SubmitChoice(EQTEResult::DuzYol);
}

void UTrackSwitchQTEWidget::HandleAyrimClicked() {
	if (QTEComponent) QTEComponent->SubmitChoice(EQTEResult::Ayrim);
}
void UTrackSwitchQTEWidget::SetButtonText(FText DuzYol, FText Ayrim) {
	if (Txt_DuzYol) Txt_DuzYol->SetText(DuzYol);
	if (Txt_Ayrim) Txt_Ayrim->SetText(Ayrim);
}
void UTrackSwitchQTEWidget::SetRemainingTime(float remainingTime) {
	FNumberFormattingOptions Options;
	Options.MinimumFractionalDigits = 1;
	Options.MaximumFractionalDigits = 1;
	if (RemainingTime) {
		RemainingTime->SetText(FText::AsNumber(remainingTime, &Options));
	}
}
void UTrackSwitchQTEWidget::SetProgressBar(float remainingTime) {
	if (RemainingTimeProgressBar) {
		RemainingTimeProgressBar->SetPercent(remainingTime / 4.0f);
	}
}
void UTrackSwitchQTEWidget::SetRemainingTimeouts(
	int32 RemainingCount, int32 MaxCount)
{
	if (RemainingTimeouts)
	{
		RemainingTimeouts->SetText(
			FText::Format(
				NSLOCTEXT("SonMakas", "AmirPatience",
					"Amirin sabrı: {0}/{1}"),
				FText::AsNumber(RemainingCount),
				FText::AsNumber(MaxCount)
			)
		);
	}
}

