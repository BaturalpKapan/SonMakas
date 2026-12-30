// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Components/Button.h"
#include "Components/WidgetSwitcher.h"
#include <Player/SonMakasPlayerController.h>
#include <Components/ComboBoxString.h>
#include <Components/TextBlock.h>
#include <Components/Slider.h>
#include "Components/Image.h"
#include "GenericPlatform/GenericApplication.h"
#include <vector>
#include <unordered_map>
#include "PauseMenuWidget.generated.h"

class UMaterialInstanceDynamic;




/**
 * 
 */
UCLASS()
class SONMAKAS_API UPauseMenuWidget : public UUserWidget
{
	GENERATED_BODY()
private:
	virtual void NativeOnInitialized() override;

	TArray<FIntPoint> SupportedResolutions;
	TArray<FIntPoint> SupportedResolutions16x9;
	TArray<FIntPoint> SupportedResolutions16x10;
	TArray<FIntPoint> SupportedResolutions21x9;
	TArray<FIntPoint> SupportedResolutions4x3;
	FDisplayMetrics Metrics;

	UPROPERTY(EditDefaultsOnly)
	TSubclassOf<AActor> HDRPlaneClass;

	UPROPERTY()
	TObjectPtr<AActor> HDRPlane;

	UPROPERTY()
	TObjectPtr<UMaterialInstanceDynamic> KalibrasyonBackgroundMaterial;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Ayarlar;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_OyundanCik;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Kontroller;

	UFUNCTION()
	void HandleSettingsClicked();
	UFUNCTION()
	void HandleControllersClicked();
	UFUNCTION()
	void HandleQuitClicked();
	

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UWidgetSwitcher> MenuSwitcher;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UWidgetSwitcher> SettingsSwitcher;

	UPROPERTY(EditAnywhere, Category = "SonMakasPlayerController")
	ASonMakasPlayerController* SonMakasPlayerController;
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Ekran;
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Grafikler;
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Performans;
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Ses;
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Oynanis;
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Arayuz;
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Erisilebilirlik;
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Dil;

	//Ekran Sayfası

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UComboBoxString> Combo_Monitor;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UComboBoxString> Combo_Cozunurluk;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UComboBoxString> Combo_EkranModu;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UComboBoxString> Combo_EnBoyOrani;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UComboBoxString>Combo_MaksimumFPS;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UComboBoxString> Combo_VSync;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UComboBoxString> Combo_HDR;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<USlider> Slider_Parlaklik;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<USlider> Slider_Kontrast;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Txt_ParlaklikDeger;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Txt_KontrastDeger;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_HDRKalibrasyonu;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UImage> Disp_ReferansGorsel;

	UPROPERTY()
	TObjectPtr<UMaterialInstanceDynamic> PreviewMaterial;


	//HDR Kalibrasyon Sayfası

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<USlider> Slider_HDRTepeParlakligi;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<USlider> Slider_HDRBeyazSeviyesi;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<USlider> Slider_HDRSiyahSeviyesi;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Txt_HDRTepeParlakligiDeger;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Txt_HDRBeyazSeviyesiDeger;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Txt_HDRSiyahSeviyesiDeger;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_HDRUygula;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_HDRSifirla;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_HDRGeri;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UWidgetSwitcher> HDRCalibrationSwitcher;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_HDRTepeIleri;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_HDRSiyahIleri;

	//Garphics
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UComboBoxString> Combo_GenelGrafikKalitesi;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UComboBoxString> Combo_GorusMesafesi;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UComboBoxString> Combo_DokuKalitesi;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UComboBoxString> Combo_GolgeKalitesi;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UComboBoxString> Combo_KureselAydinlatmaKalitesi;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UComboBoxString> Combo_YansimaKalitesi;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UComboBoxString> Combo_KenarYumusatmaKalitesi;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UComboBoxString> Combo_SonIslemeKalitesi;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UComboBoxString> Combo_BitkiOrtusuKalitesi;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UComboBoxString> Combo_Bloom;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UComboBoxString> Combo_RayTracing;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<USlider> Slider_MotionBlur;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Txt_MotionBlurDeger;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_GrafikUygula;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_GrafikSifirla;

public: 
	UFUNCTION()
	void TurnBackToPauseScreen();
	UFUNCTION()
	void HandleScreenClicked();
	UFUNCTION()
	void HandleGraphicsClicked();
	UFUNCTION()
	void HandlePerformanceClicked();
	UFUNCTION()
	void HandleVoiceClicked();
	UFUNCTION()
	void HandleGameplayClilcked();
	UFUNCTION()
	void HandleInterfaceClicked();
	UFUNCTION()
	void HandleAccesibilityClicked();
	UFUNCTION()
	void HandleLanguageClicked();
	UFUNCTION()
	void HandleVSyncChanged(FString SelectedItem, ESelectInfo::Type SelectionType);
	UFUNCTION()
	void HandleResolutionChanged(FString SelectedItem, ESelectInfo::Type SelectionType);
	UFUNCTION()
	void HandleScreenModeChanged(FString SelectedItem, ESelectInfo::Type SelectionType);
	UFUNCTION()
	void HandleMaxFPSChanged(FString SelectedItem, ESelectInfo::Type SelectionType);
	UFUNCTION()
	void HandleRatioChanged(FString SelectedItem, ESelectInfo::Type SelectionType);
	UFUNCTION()
	void HandleBrightnessChanged(float Value);
	UFUNCTION()
	void HandleContrastChanged(float Value);
	UFUNCTION()
	void HandleMonitorChanged(FString SelectedItem, ESelectInfo::Type SelectionType);
	UFUNCTION()
	void HandleHDRChanged(FString SelectedItem, ESelectInfo::Type SelectionType);
	UFUNCTION()
	void HandleHDRCalibrationClicked();
	UFUNCTION()
	void HandleBlackNextPageClicked();
	UFUNCTION()
	void HandlePreviousPageClicked();
	UFUNCTION()
	void HandleResetClicked();
	UFUNCTION()
	void HandlePeakHDRNextPageClicked();
	UFUNCTION()
	void HandleBlackHDRLevelChanged(float Value);
	UFUNCTION()
	void HandlePeakHDRChanged(float Value);
	UFUNCTION()
	void HandleWhiteHDRLevelChanged(float Value);
	UFUNCTION()
	void HandleApplyClicked();


	void RefreshResolution(FString Res);
	void EndHDRCalibration();

	FString GetAspectRatioLabel(const FIntPoint& Res);

	//Graphics
	UFUNCTION()
	void HandleViewDistanceChanged(FString SelectedItem, ESelectInfo::Type SelectionType);
	UFUNCTION()
	void HandleGraphicsApplyClicked();
	UFUNCTION()
	void HandleTextureQualityChanged(FString SelectedItem, ESelectInfo::Type SelectionType);
	UFUNCTION()
	void HandleShadowQualityChanged(FString SelectedItem, ESelectInfo::Type SelectionType);
	UFUNCTION()
	void HandleGlobalIlluminationQualityChanged(FString SelectedItem, ESelectInfo::Type SelectionType);
	UFUNCTION()
	void HandleReflectionQualityChanged(FString SelectedItem, ESelectInfo::Type SelectionType);
	UFUNCTION()
	void HandleAntiAliasingQualityChanged(FString SelectedItem, ESelectInfo::Type SelectionType);
	UFUNCTION()
	void HandlePostProcessingQualityChanged(FString SelectedItem, ESelectInfo::Type SelectionType);
	UFUNCTION()
	void  HandleFoliageQualityChanged(FString SelectedItem, ESelectInfo::Type SelectionType);
	UFUNCTION()
	void HandleBloomChanged(FString SelectedItem, ESelectInfo::Type SelectionType);
	UFUNCTION()
	void HandleRayTracingChanged(FString SelectedItem, ESelectInfo::Type SelectionType);
	UFUNCTION()
	void HandleMotionBlurChanged(float Value);
	UFUNCTION()
	void HandleGeneralGraphicsChanged(FString SelectedItem, ESelectInfo::Type SelectionType);

	void RefreshGeneralGraphics();
};

