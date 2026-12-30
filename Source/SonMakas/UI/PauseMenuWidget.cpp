// Fill out your copyright notice in the Description page of Project Settings.


#include "UI/PauseMenuWidget.h"
#include <Player/SonMakasPlayerController.h>
#include "Kismet/KismetSystemLibrary.h"
#include "GameFramework/GameUserSettings.h"
#include "Engine/Engine.h"
#include "HAL/IConsoleManager.h"
#include "Game/SonMakasGameUserSettings.h"
#include <Camera/CameraComponent.h>


void UPauseMenuWidget::NativeOnInitialized()
{
	Super::NativeOnInitialized();

	SonMakasPlayerController = Cast<ASonMakasPlayerController>(GetOwningPlayer());
	if (Btn_Ayarlar) Btn_Ayarlar->OnClicked.AddDynamic(this, &UPauseMenuWidget::HandleSettingsClicked);
	if (Btn_OyundanCik) Btn_OyundanCik->OnClicked.AddDynamic(this, &UPauseMenuWidget::HandleQuitClicked);
	if (Btn_Kontroller) Btn_Kontroller->OnClicked.AddDynamic(this, &UPauseMenuWidget::HandleControllersClicked);
	if (Btn_Ekran) Btn_Ekran->OnClicked.AddDynamic(this, &UPauseMenuWidget::HandleScreenClicked);
	if (Btn_Grafikler) Btn_Grafikler->OnClicked.AddDynamic(this, &UPauseMenuWidget::HandleGraphicsClicked);
	if (Btn_Performans) Btn_Performans->OnClicked.AddDynamic(this, &UPauseMenuWidget::HandlePerformanceClicked);
	if (Btn_Ses)  Btn_Ses->OnClicked.AddDynamic(this, &UPauseMenuWidget::HandleVoiceClicked);
	if (Btn_Oynanis) Btn_Oynanis->OnClicked.AddDynamic(this, &UPauseMenuWidget::HandleGameplayClilcked);
	if (Btn_Arayuz)  Btn_Arayuz->OnClicked.AddDynamic(this, &UPauseMenuWidget::HandleInterfaceClicked);
	if (Btn_Erisilebilirlik) Btn_Erisilebilirlik->OnClicked.AddDynamic(this, &UPauseMenuWidget::HandleAccesibilityClicked);
	if (Btn_Dil) Btn_Dil->OnClicked.AddDynamic(this, &UPauseMenuWidget::HandleLanguageClicked);

	if (Combo_VSync) {
		Combo_VSync->AddOption(TEXT("Açık"));
		Combo_VSync->AddOption(TEXT("Kapalı"));
		Combo_VSync->OnSelectionChanged.AddDynamic(this, &UPauseMenuWidget::HandleVSyncChanged);
	}

	if (Combo_Cozunurluk) {
		UKismetSystemLibrary::GetSupportedFullscreenResolutions(SupportedResolutions);
		for (FIntPoint res : SupportedResolutions) {
			FString Ratio = GetAspectRatioLabel(res);
			if (Ratio == TEXT("16:9")) {
				SupportedResolutions16x9.Add(res);
			}
			else if (Ratio == TEXT("16:10")) {
				SupportedResolutions16x10.Add(res);
			}
			else if (Ratio == TEXT("21:9")) {
				SupportedResolutions21x9.Add(res);
			}
			else if (Ratio == TEXT("4:3")) {
				SupportedResolutions4x3.Add(res);
			}
		}
		Combo_Cozunurluk->OnSelectionChanged.AddDynamic(this, &UPauseMenuWidget::HandleResolutionChanged);
	}

	if (Combo_EkranModu) {
		Combo_EkranModu->AddOption(TEXT("Tam Ekran"));
		Combo_EkranModu->AddOption(TEXT("Pencereli Tam Ekran"));
		Combo_EkranModu->AddOption(TEXT("Pencereli"));
		Combo_EkranModu->OnSelectionChanged.AddDynamic(this, &UPauseMenuWidget::HandleScreenModeChanged);
	}
	if (Combo_MaksimumFPS) {
		const TArray<int32> FpsOptions = { 30, 60, 75, 90, 120, 144, 165, 240, 300, 360 };
		for (int32 option : FpsOptions) {
			Combo_MaksimumFPS->AddOption(FString::FromInt(option));
		}
		Combo_MaksimumFPS->AddOption(TEXT("Sınırsız"));
		Combo_MaksimumFPS->OnSelectionChanged.AddDynamic(this, &UPauseMenuWidget::HandleMaxFPSChanged);
	}
	if (Combo_EnBoyOrani) {
		Combo_EnBoyOrani->AddOption(TEXT("16:9"));
		Combo_EnBoyOrani->AddOption(TEXT("16:10"));
		if (SupportedResolutions21x9.Num() > 0) Combo_EnBoyOrani->AddOption(TEXT("21:9"));
		Combo_EnBoyOrani->AddOption(TEXT("4:3"));
		Combo_EnBoyOrani->OnSelectionChanged.AddDynamic(this, &UPauseMenuWidget::HandleRatioChanged);
	}

	if (Slider_Parlaklik) {
		Slider_Parlaklik->SetMinValue(0);
		Slider_Parlaklik->SetMaxValue(100);
		Slider_Parlaklik->SetStepSize(0.1f);
		Slider_Parlaklik->OnValueChanged.AddDynamic(this, &UPauseMenuWidget::HandleBrightnessChanged);
	}
	if (Slider_Kontrast) {
		Slider_Kontrast->SetMinValue(0);
		Slider_Kontrast->SetMaxValue(100);
		Slider_Kontrast->SetStepSize(1.f);
		Slider_Kontrast->OnValueChanged.AddDynamic(this, &UPauseMenuWidget::HandleContrastChanged);
	} 
	if (Combo_Monitor) {
		Combo_Monitor->OnSelectionChanged.AddDynamic(this, &UPauseMenuWidget::HandleMonitorChanged);
	}
	if (Combo_HDR) {
		Combo_HDR->AddOption(TEXT("Açık"));
		Combo_HDR->AddOption(TEXT("Kapalı"));
		Combo_HDR->OnSelectionChanged.AddDynamic(this, &UPauseMenuWidget::HandleHDRChanged);
	}
	if (Btn_HDRKalibrasyonu) Btn_HDRKalibrasyonu->OnClicked.AddDynamic(this, &UPauseMenuWidget::HandleHDRCalibrationClicked);
	if (Btn_HDRSiyahIleri) Btn_HDRSiyahIleri->OnClicked.AddDynamic(this, &UPauseMenuWidget::HandleBlackNextPageClicked);
	if (Btn_HDRGeri) Btn_HDRGeri->OnClicked.AddDynamic(this, &UPauseMenuWidget::HandlePreviousPageClicked);
	if (Btn_HDRSifirla) Btn_HDRSifirla->OnClicked.AddDynamic(this, &UPauseMenuWidget::HandleResetClicked);
	if (Btn_HDRTepeIleri) Btn_HDRTepeIleri->OnClicked.AddDynamic(this, &UPauseMenuWidget::HandlePeakHDRNextPageClicked);

	if (Slider_HDRSiyahSeviyesi) {
		Slider_HDRSiyahSeviyesi->SetMinValue(100);
		Slider_HDRSiyahSeviyesi->SetMaxValue(400);
		Slider_HDRSiyahSeviyesi->SetStepSize(5);
		Slider_HDRSiyahSeviyesi->SetValue(203);
		Slider_HDRSiyahSeviyesi->OnValueChanged.AddDynamic(this, &UPauseMenuWidget::HandleBlackHDRLevelChanged);
	}
	if (Slider_HDRTepeParlakligi) {
		Slider_HDRTepeParlakligi->SetMinValue(400);
		Slider_HDRTepeParlakligi->SetMaxValue(2000);
		Slider_HDRTepeParlakligi->SetStepSize(100);
		Slider_HDRTepeParlakligi->SetValue(1000);
		Slider_HDRTepeParlakligi->OnValueChanged.AddDynamic(this, &UPauseMenuWidget::HandlePeakHDRChanged);
	}
	if (Slider_HDRBeyazSeviyesi) {
		Slider_HDRBeyazSeviyesi->SetMinValue(0.5f);
		Slider_HDRBeyazSeviyesi->SetMaxValue(2.0f);
		Slider_HDRBeyazSeviyesi->SetStepSize(0.05f);
		Slider_HDRBeyazSeviyesi->SetValue(1.0f);
		Slider_HDRBeyazSeviyesi->OnValueChanged.AddDynamic(this, &UPauseMenuWidget::HandleWhiteHDRLevelChanged);
	}
	if (Btn_HDRUygula) Btn_HDRUygula->OnClicked.AddDynamic(this, &UPauseMenuWidget::HandleApplyClicked);
	if (Combo_GorusMesafesi)Combo_GorusMesafesi->OnSelectionChanged.AddDynamic(this, &UPauseMenuWidget::HandleViewDistanceChanged);
	if (Btn_GrafikUygula) Btn_GrafikUygula->OnClicked.AddDynamic(this, &UPauseMenuWidget::HandleGraphicsApplyClicked);
	if (Combo_DokuKalitesi)Combo_DokuKalitesi->OnSelectionChanged.AddDynamic(this, &UPauseMenuWidget::HandleTextureQualityChanged);
	if (Combo_GolgeKalitesi)Combo_GolgeKalitesi->OnSelectionChanged.AddDynamic(this, &UPauseMenuWidget::HandleShadowQualityChanged);
	if (Combo_KureselAydinlatmaKalitesi)Combo_KureselAydinlatmaKalitesi->OnSelectionChanged.AddDynamic(this, &UPauseMenuWidget::HandleGlobalIlluminationQualityChanged);
	if (Combo_YansimaKalitesi)Combo_YansimaKalitesi->OnSelectionChanged.AddDynamic(this, &UPauseMenuWidget::HandleReflectionQualityChanged);
	if (Combo_KenarYumusatmaKalitesi) Combo_KenarYumusatmaKalitesi->OnSelectionChanged.AddDynamic(this, &UPauseMenuWidget::HandleAntiAliasingQualityChanged);
	if (Combo_SonIslemeKalitesi)Combo_SonIslemeKalitesi->OnSelectionChanged.AddDynamic(this, &UPauseMenuWidget::HandlePostProcessingQualityChanged);
	if (Combo_BitkiOrtusuKalitesi)Combo_BitkiOrtusuKalitesi->OnSelectionChanged.AddDynamic(this, &UPauseMenuWidget::HandleFoliageQualityChanged);
	if (Combo_Bloom)Combo_Bloom->OnSelectionChanged.AddDynamic(this, &UPauseMenuWidget::HandleBloomChanged);
	if (Combo_RayTracing) Combo_RayTracing->OnSelectionChanged.AddDynamic(this, &UPauseMenuWidget::HandleRayTracingChanged);
	if (Slider_MotionBlur)Slider_MotionBlur->OnValueChanged.AddDynamic(this, &UPauseMenuWidget::HandleMotionBlurChanged);// min:0,max:100,step size; 1, value:0 :: widgetta ayarlı
	if (Combo_GenelGrafikKalitesi) Combo_GenelGrafikKalitesi->OnSelectionChanged.AddDynamic(this, &UPauseMenuWidget::HandleGeneralGraphicsChanged);

	UGameUserSettings* Settings = UGameUserSettings::GetGameUserSettings();
	//Default değerlerin ayralra girildiğinde gözükmesi
	// VSync
	Combo_VSync->SetSelectedOption(Settings->IsVSyncEnabled() ? TEXT("Açık") : TEXT("Kapalı"));
	//EkranModu
	switch (Settings->GetFullscreenMode())
	{
	case EWindowMode::Fullscreen:         Combo_EkranModu->SetSelectedOption(TEXT("Tam Ekran")); break;
	case EWindowMode::WindowedFullscreen: Combo_EkranModu->SetSelectedOption(TEXT("Pencereli Tam Ekran")); break;
	case EWindowMode::Windowed:           Combo_EkranModu->SetSelectedOption(TEXT("Pencereli")); break;
	}
	// Maksimum FPS
	float Limit = Settings->GetFrameRateLimit();
	if (Limit <= 0.f)
	{
		Combo_MaksimumFPS->SetSelectedOption(TEXT("Sınırsız"));
	}
	else
	{
		Combo_MaksimumFPS->SetSelectedOption(FString::FromInt(FMath::RoundToInt(Limit)));
	}
	// En-boy + Çözünürlük 
	FIntPoint Res = Settings->GetScreenResolution();
	FString Aspect = UPauseMenuWidget::GetAspectRatioLabel(Res);
	Combo_EnBoyOrani->SetSelectedOption(Aspect);
	RefreshResolution(Aspect);
	UE_LOG(LogTemp, Warning, TEXT("Mevcut cozunurluk: %dx%d | Oran: %s | Listede %d secenek var"),
		Res.X, Res.Y, *Aspect, Combo_Cozunurluk->GetOptionCount());
	Combo_Cozunurluk->SetSelectedOption(FString::Printf(TEXT("%dx%d"), Res.X, Res.Y));
	//Parlaklık
	Slider_Parlaklik->SetValue((GEngine->DisplayGamma - 1) / 3 * 100);
	//Contrast
	USonMakasGameUserSettings* MySettings = USonMakasGameUserSettings::Get();
	//Contrast Ayarlkardaki Widget İçin
	PreviewMaterial = Disp_ReferansGorsel->GetDynamicMaterial();
	PreviewMaterial->SetScalarParameterValue(TEXT("Contrast"), USonMakasGameUserSettings::Get()->GetContrast());
	Slider_Kontrast->SetValue((MySettings->GetContrast()-0.5) * 100);
	//Monitör Seçimi
	if (Combo_Monitor) {
		FDisplayMetrics::RebuildDisplayMetrics(Metrics);
		for (const FMonitorInfo& Monitor : Metrics.MonitorInfo) {
			Combo_Monitor->AddOption(Monitor.Name);
		}
		FVector2D Kose = GetWorld()->GetGameViewport()->GetWindow()->GetPositionInScreen();
		FVector2D boyut = GetWorld()->GetGameViewport()->GetWindow()->GetSizeInScreen();
		FVector2D MiddelPoint = (Kose + boyut) / 2;
		int MonitorIndex = 0;
		for (const FMonitorInfo& Monitor : Metrics.MonitorInfo) {
			if (Monitor.DisplayRect.Left <= MiddelPoint.X && MiddelPoint.X < Monitor.DisplayRect.Right) {
				if (Monitor.DisplayRect.Top <= MiddelPoint.Y && MiddelPoint.Y < Monitor.DisplayRect.Bottom) {
					Combo_Monitor->SetSelectedIndex(MonitorIndex);
				}
			}
			MonitorIndex += 1;
		}
		
	}
	//HDR

	if (Combo_HDR) {
		if (Settings->SupportsHDRDisplayOutput()) {
			if (Settings->IsHDREnabled()) {
				Combo_HDR->SetSelectedOption(TEXT("Açık"));
				Btn_HDRKalibrasyonu->SetIsEnabled(true);
			}
			else {
				Combo_HDR->SetSelectedOption(TEXT("Kapalı"));
			}
		}
		else {
			Combo_HDR->SetIsEnabled(false);
			Btn_HDRKalibrasyonu->SetIsEnabled(false);
		}
	}
	if (Slider_HDRSiyahSeviyesi) Slider_HDRSiyahSeviyesi->SetValue(Settings->GetHDRPaperWhiteNits());
	if (Slider_HDRTepeParlakligi && Settings->IsHDREnabled()) 
		Slider_HDRTepeParlakligi->SetValue(Settings->GetCurrentHDRDisplayNits());
	if (Slider_HDRBeyazSeviyesi)Slider_HDRBeyazSeviyesi->SetValue(MySettings->GetWhiteHDRLevel());
	//Graphics
	if (Combo_GorusMesafesi) Combo_GorusMesafesi->SetSelectedIndex(Settings->GetViewDistanceQuality());
	if (Combo_DokuKalitesi) Combo_DokuKalitesi->SetSelectedIndex(Settings->GetTextureQuality());
	if (Combo_GolgeKalitesi) Combo_GolgeKalitesi->SetSelectedIndex(Settings->GetShadowQuality());
	if (Combo_KureselAydinlatmaKalitesi) Combo_KureselAydinlatmaKalitesi->SetSelectedIndex(Settings->GetGlobalIlluminationQuality());
	if (Combo_YansimaKalitesi) Combo_YansimaKalitesi->SetSelectedIndex(Settings->GetReflectionQuality());
	if (Combo_KenarYumusatmaKalitesi) Combo_KenarYumusatmaKalitesi->SetSelectedIndex(Settings->GetAntiAliasingQuality());
	if (Combo_SonIslemeKalitesi) Combo_SonIslemeKalitesi->SetSelectedIndex(Settings->GetPostProcessingQuality());
	if (Combo_BitkiOrtusuKalitesi) Combo_BitkiOrtusuKalitesi->SetSelectedIndex(Settings->GetFoliageQuality());
	if (Combo_Bloom) Combo_Bloom->SetSelectedIndex(MySettings->GetBloomEnabled() ? 1 : 0);
	if (Combo_RayTracing) Combo_RayTracing->SetSelectedIndex(MySettings->IsRayTracingEnabled() ? 1 : 0);
	if (Slider_MotionBlur)Slider_MotionBlur->SetValue(MySettings->GetMotionBlur());
	if (Txt_MotionBlurDeger)Txt_MotionBlurDeger->SetText(FText::AsNumber(FMath::RoundToInt(MySettings->GetMotionBlur())));
	if (Combo_GenelGrafikKalitesi)	RefreshGeneralGraphics();
}

void UPauseMenuWidget::HandleSettingsClicked() {
	MenuSwitcher->SetActiveWidgetIndex(1);
	SettingsSwitcher->SetActiveWidgetIndex(0);
	SonMakasPlayerController->SetGameState(EMenuState::Settings);

}

void UPauseMenuWidget::HandleControllersClicked() {
	MenuSwitcher->SetActiveWidgetIndex(2);
	SonMakasPlayerController->SetGameState(EMenuState::Controls);
}

void UPauseMenuWidget::HandleQuitClicked() {
	UKismetSystemLibrary::QuitGame(GetWorld(), GetOwningPlayer(), EQuitPreference::Quit, false);
}
void UPauseMenuWidget::TurnBackToPauseScreen() {
	MenuSwitcher->SetActiveWidgetIndex(0);
}

void UPauseMenuWidget::HandleScreenClicked() {
	SettingsSwitcher->SetActiveWidgetIndex(0);
}
void UPauseMenuWidget::HandleGraphicsClicked() {
	SettingsSwitcher->SetActiveWidgetIndex(1);
}
void UPauseMenuWidget::HandlePerformanceClicked() {
	SettingsSwitcher->SetActiveWidgetIndex(2);
}
void UPauseMenuWidget::HandleVoiceClicked() {
	SettingsSwitcher->SetActiveWidgetIndex(3);
}
void UPauseMenuWidget::HandleGameplayClilcked() {
	SettingsSwitcher->SetActiveWidgetIndex(4);
}
void UPauseMenuWidget::HandleInterfaceClicked() {
	SettingsSwitcher->SetActiveWidgetIndex(5);
}
void UPauseMenuWidget::HandleAccesibilityClicked() {
	SettingsSwitcher->SetActiveWidgetIndex(6);
}
void UPauseMenuWidget::HandleLanguageClicked() {
	SettingsSwitcher->SetActiveWidgetIndex(7);
}
void UPauseMenuWidget::HandleVSyncChanged(FString SelectedItem, ESelectInfo::Type SelectionType) {
	if (SelectionType == ESelectInfo::Direct) return;
	UGameUserSettings* Settings = UGameUserSettings::GetGameUserSettings();
	if (SelectedItem == TEXT("Açık")) {
		Settings->SetVSyncEnabled(true);
	}
	else {
		Settings->SetVSyncEnabled(false);
	}
	Settings->ApplySettings(false);   
}
void  UPauseMenuWidget::HandleResolutionChanged(FString SelectedItem, ESelectInfo::Type SelectionType) {
	if (SelectionType == ESelectInfo::Direct) return;
	UGameUserSettings* Settings = UGameUserSettings::GetGameUserSettings();
	FString Left, Right;
	SelectedItem.Split(TEXT("x"), &Left, &Right);
	int32 Width = FCString::Atoi(*Left);
	int32 Height = FCString::Atoi(*Right);
	FIntPoint Resolution(Width,Height);
	Settings->SetScreenResolution(Resolution);
	Settings->ApplySettings(false);
}
void UPauseMenuWidget::HandleScreenModeChanged(FString SelectedItem, ESelectInfo::Type SelectionType) {
	if (SelectionType == ESelectInfo::Direct) return;
	UGameUserSettings* Settings = UGameUserSettings::GetGameUserSettings();
	if (SelectedItem == "Tam Ekran") {
		Settings->SetFullscreenMode(EWindowMode::Fullscreen);
	}
	else if (SelectedItem == "Pencereli Tam Ekran") {
		Settings->SetFullscreenMode(EWindowMode::WindowedFullscreen);
	}
	else if (SelectedItem == "Pencereli") {
		Settings->SetFullscreenMode(EWindowMode::Windowed);
	}
	Settings->ApplySettings(false);
}
void UPauseMenuWidget::HandleMaxFPSChanged(FString SelectedItem, ESelectInfo::Type SelectionType) {
	if (SelectionType == ESelectInfo::Direct) return;
	UGameUserSettings* Settings = UGameUserSettings::GetGameUserSettings();
	int32 MaxFPS = FCString::Atoi(*SelectedItem);
	Settings->SetFrameRateLimit(MaxFPS);
	Settings->ApplySettings(false);
}
FString UPauseMenuWidget::GetAspectRatioLabel(const FIntPoint& Res) {
	float Ratio = (float)Res.X / Res.Y;
	if (FMath::IsNearlyEqual(Ratio, 16.f / 9.f, 0.02f)) {
		return "16:9";
	}
	else if (FMath::IsNearlyEqual(Ratio, 16.f / 10.f, 0.02f)) {
		return "16:10";
	}
	else if (FMath::IsNearlyEqual(Ratio, 21.f / 9.f, 0.07f)) {
		return "21:9";
	}
	else if (FMath::IsNearlyEqual(Ratio, 4.f / 3.f, 0.02f)) {
		return "4:3";
	}
	return "0:0";
}
void UPauseMenuWidget::HandleRatioChanged(FString SelectedItem, ESelectInfo::Type SelectionType) {
	if (SelectionType == ESelectInfo::Direct) return;
	UGameUserSettings* Settings = UGameUserSettings::GetGameUserSettings();
	if (SelectedItem == TEXT("16:9")) {
		UPauseMenuWidget::RefreshResolution("16:9");
	}
	else if (SelectedItem == TEXT("16:10")) {
		UPauseMenuWidget::RefreshResolution("16:10");
	}
	else if (SelectedItem == TEXT("21:9")) {
		UPauseMenuWidget::RefreshResolution("21:9");
	}
	else if (SelectedItem == TEXT("4:3")) {
		UPauseMenuWidget::RefreshResolution("4:3");
	}
}
void UPauseMenuWidget::RefreshResolution(FString Res) {
	Combo_Cozunurluk->ClearOptions();
	if (Res == TEXT("16:9")) {
		for (FIntPoint res : SupportedResolutions16x9) {
			Combo_Cozunurluk->AddOption(FString::Printf(TEXT("%dx%d"), res.X, res.Y));
		}
	}
	else if (Res == TEXT("16:10")) {
		for (FIntPoint res : SupportedResolutions16x10) {
			Combo_Cozunurluk->AddOption(FString::Printf(TEXT("%dx%d"), res.X, res.Y));
		}
	}
	else if (Res == TEXT("21:9")) {
		for (FIntPoint res : SupportedResolutions21x9) {
			Combo_Cozunurluk->AddOption(FString::Printf(TEXT("%dx%d"), res.X, res.Y));
		}
	}
	else if (Res == TEXT("4:3")) {
		for (FIntPoint res : SupportedResolutions4x3) {
			Combo_Cozunurluk->AddOption(FString::Printf(TEXT("%dx%d"), res.X, res.Y));
		}
	}
}
void UPauseMenuWidget::HandleBrightnessChanged(float Value) {
	USonMakasGameUserSettings* Settings = USonMakasGameUserSettings::Get();
	//min gamma: 1, max gamma 4
	float gamma = ((Value / 100) * 3) + 1;
	GEngine->DisplayGamma = gamma;
	Txt_ParlaklikDeger->SetText(FText::AsNumber(FMath::RoundToInt(Value)));
	Settings->SetBrigtness(gamma);
	Settings->SaveSettings();
}
void UPauseMenuWidget::HandleContrastChanged(float Value) {
	USonMakasGameUserSettings* Settings = USonMakasGameUserSettings::Get();
	SonMakasPlayerController->Volume->Settings.bOverride_ColorContrast = true;
	SonMakasPlayerController->Volume->Settings.ColorContrast = FVector4((Value / 100) + 0.5, (Value / 100) + 0.5, (Value / 100) + 0.5, 1.f);
	Txt_KontrastDeger->SetText(FText::AsNumber(FMath::RoundToInt(Value)));
	Settings->SetContrast((Value / 100) + 0.5);
	PreviewMaterial->SetScalarParameterValue(TEXT("Contrast"), (Value / 100) + 0.5);
	Settings->SaveSettings();
}
void UPauseMenuWidget::HandleMonitorChanged(FString SelectedItem, ESelectInfo::Type SelectionType) {
	if (SelectionType == ESelectInfo::Direct) return;
	USonMakasGameUserSettings* Settings = USonMakasGameUserSettings::Get();
	Settings->SetDisplayProperties(Metrics.MonitorInfo[Combo_Monitor->GetSelectedIndex()].ID, Combo_Monitor->GetSelectedIndex());
	Settings->ApplySettings(false);
}
void UPauseMenuWidget::HandleHDRChanged(FString SelectedItem, ESelectInfo::Type SelectionType) {
	if (SelectionType == ESelectInfo::Direct) return;
	USonMakasGameUserSettings* Settings = USonMakasGameUserSettings::Get();
	if (SelectedItem == TEXT("Açık")) {
		Settings->EnableHDRDisplayOutput(true);
		Btn_HDRKalibrasyonu->SetIsEnabled(true);
	}
	else if (SelectedItem == TEXT("Kapalı")) {
		Settings->EnableHDRDisplayOutput(false);
		Btn_HDRKalibrasyonu->SetIsEnabled(false);
	}
	Settings->ApplySettings(false);
}
void UPauseMenuWidget::HandleHDRCalibrationClicked() {
	HDRPlane = GetWorld()->SpawnActor<AActor>(HDRPlaneClass);
	UCameraComponent* Camera = GetOwningPlayer()->PlayerCameraManager->GetViewTarget()->FindComponentByClass<UCameraComponent>();
	if (HDRPlane && Camera) {
		HDRPlane->AttachToComponent(Camera, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
		HDRPlane->SetActorRelativeLocation(FVector(100.f,0.f,0.f));
		HDRPlane->SetActorRelativeRotation(FRotator(90.f,0.f,0.f));
		HDRPlane->AddActorLocalRotation(FRotator(0.f, 90.f, 0.f));
		HDRPlane->SetActorScale3D(FVector(0.3f));
		HDRPlane->SetActorHiddenInGame(true);
		UStaticMeshComponent* Mesh = HDRPlane->FindComponentByClass<UStaticMeshComponent>();
		if (Mesh) KalibrasyonBackgroundMaterial = Mesh->CreateDynamicMaterialInstance(0);
		APostProcessVolume* Volume = SonMakasPlayerController->Volume;
		if (Volume) {
			Volume->Settings.bOverride_AutoExposureMinBrightness = true;
			Volume->Settings.bOverride_AutoExposureMaxBrightness = true;
			Volume->Settings.AutoExposureMinBrightness = 0.f;
			Volume->Settings.AutoExposureMaxBrightness = 0.f;
		}
	}
	SettingsSwitcher->SetActiveWidgetIndex(8);
	HDRCalibrationSwitcher->SetActiveWidgetIndex(0);
}
void UPauseMenuWidget::HandleBlackNextPageClicked() {
	HDRCalibrationSwitcher->SetActiveWidgetIndex(1);
	if (KalibrasyonBackgroundMaterial) {
		HDRPlane->SetActorHiddenInGame(true);
		KalibrasyonBackgroundMaterial->SetScalarParameterValue(TEXT("BackgroundIntensity"), 64.f);
		KalibrasyonBackgroundMaterial->SetScalarParameterValue(TEXT("LogoIntensity"), 50.f);
	}
}
void UPauseMenuWidget::HandlePreviousPageClicked() {
	int32 activeIndex = HDRCalibrationSwitcher->GetActiveWidgetIndex();
	if (activeIndex == 0) {
		SettingsSwitcher->SetActiveWidgetIndex(0);
		EndHDRCalibration();
	}
	else if (activeIndex == 1) {
		HDRCalibrationSwitcher->SetActiveWidgetIndex(0);
		HDRPlane->SetActorHiddenInGame(true);
	}
	else if (activeIndex == 2) {
		HDRCalibrationSwitcher->SetActiveWidgetIndex(1);
	}
}
void UPauseMenuWidget::HandleResetClicked() {
	int32 activeIndex = HDRCalibrationSwitcher->GetActiveWidgetIndex();
	if (activeIndex == 0) {
		Slider_HDRSiyahSeviyesi->SetValue(203);
	}
	else if (activeIndex == 1) {
		Slider_HDRTepeParlakligi->SetValue(1000);
	}
	else if (activeIndex == 2) {
		Slider_HDRBeyazSeviyesi->SetValue(1.0f);
	}
}
void UPauseMenuWidget::HandlePeakHDRNextPageClicked() {
	HDRCalibrationSwitcher->SetActiveWidgetIndex(2);
}
void UPauseMenuWidget::HandleBlackHDRLevelChanged(float Value) {
	UGameUserSettings* Settings = UGameUserSettings::GetGameUserSettings();
	Settings->SetHDRPaperWhiteNits(Value);
	IConsoleVariable* CVar = IConsoleManager::Get().FindConsoleVariable(TEXT("r.HDR.PaperWhite"));
	if (CVar) CVar->Set(Value, ECVF_SetByCode);
}

void UPauseMenuWidget::HandlePeakHDRChanged(float Value) {
	USonMakasGameUserSettings* Settings = USonMakasGameUserSettings::Get();
	Settings->SetHDRCalibrationUsed(true);
	Settings->SetMaximumHDRDisplayNits(FMath::RoundToInt(Value));
	IConsoleVariable* CVar = IConsoleManager::Get().FindConsoleVariable(TEXT("r.HDR.Display.OverrideOSMaxLuminance"));
	if (CVar) CVar->Set(1, ECVF_SetByCode);
}

void UPauseMenuWidget::HandleWhiteHDRLevelChanged(float Value) {
	USonMakasGameUserSettings* Settings = USonMakasGameUserSettings::Get();

	IConsoleVariable* CVar = IConsoleManager::Get().FindConsoleVariable(TEXT("r.HDR.UI.Level"));
	if (CVar) CVar->Set(Value, ECVF_SetByCode);
	Settings->SetWhiteHDRLevel(Value);
	Settings->SaveSettings();
}
void UPauseMenuWidget::EndHDRCalibration() {
	APostProcessVolume* Volume = SonMakasPlayerController->Volume;
	if (Volume) {
		Volume->Settings.bOverride_AutoExposureMinBrightness = false;
		Volume->Settings.bOverride_AutoExposureMaxBrightness = false;
	}
	if (HDRPlane) {
		HDRPlane->Destroy();
		HDRPlane = nullptr;
	}
}
void UPauseMenuWidget::HandleApplyClicked() {
	UGameUserSettings::GetGameUserSettings()->SaveSettings();
	EndHDRCalibration();
	SettingsSwitcher->SetActiveWidgetIndex(0);
}
void UPauseMenuWidget::HandleViewDistanceChanged(FString SelectedItem, ESelectInfo::Type SelectionType) {
	if (SelectionType == ESelectInfo::Direct) return;
	USonMakasGameUserSettings* Settings = USonMakasGameUserSettings::Get();
	int quality = Combo_GorusMesafesi->GetSelectedIndex();
	Settings->SetViewDistanceQuality(quality);
	RefreshGeneralGraphics();
}
void UPauseMenuWidget::HandleGraphicsApplyClicked() {
	USonMakasGameUserSettings* Settings = USonMakasGameUserSettings::Get();
	if (Settings->GetBloomEnabled() == 1) {
		SonMakasPlayerController->Volume->Settings.bOverride_BloomIntensity = false;
	}
	else {
		SonMakasPlayerController->Volume->Settings.bOverride_BloomIntensity = true;
		SonMakasPlayerController->Volume->Settings.BloomIntensity = 0.f;
	}
	if (Settings->IsRayTracingEnabled()) {
		IConsoleVariable* CVar = IConsoleManager::Get().FindConsoleVariable(TEXT("r.RayTracing.Enable"));
		if (CVar) CVar->Set( 1 , ECVF_SetByCode);
	}
	else {
		IConsoleVariable* CVar = IConsoleManager::Get().FindConsoleVariable(TEXT("r.RayTracing.Enable"));
		if (CVar) CVar->Set(0, ECVF_SetByCode);
	}
	IConsoleVariable* CVarMB = IConsoleManager::Get().FindConsoleVariable(TEXT("r.MotionBlur.Amount"));
	if (CVarMB) CVarMB->Set(Settings->GetMotionBlur() / 100, ECVF_SetByCode);
	Settings->ApplyNonResolutionSettings();
	Settings->SaveSettings();
}
void UPauseMenuWidget::HandleTextureQualityChanged(FString SelectedItem, ESelectInfo::Type SelectionType) {
	if (SelectionType == ESelectInfo::Direct) return;
	USonMakasGameUserSettings* Settings = USonMakasGameUserSettings::Get();
	int quality = Combo_DokuKalitesi->GetSelectedIndex();
	Settings->SetTextureQuality(quality);
	RefreshGeneralGraphics();
}
void UPauseMenuWidget::HandleShadowQualityChanged(FString SelectedItem, ESelectInfo::Type SelectionType) {
	if (SelectionType == ESelectInfo::Direct) return;
	USonMakasGameUserSettings* Settings = USonMakasGameUserSettings::Get();
	int quality = Combo_GolgeKalitesi->GetSelectedIndex();
	Settings->SetShadowQuality(quality);
	RefreshGeneralGraphics();
}
void UPauseMenuWidget::HandleGlobalIlluminationQualityChanged(FString SelectedItem, ESelectInfo::Type SelectionType) {
	if (SelectionType == ESelectInfo::Direct) return;
	USonMakasGameUserSettings* Settings = USonMakasGameUserSettings::Get();
	int quality = Combo_KureselAydinlatmaKalitesi->GetSelectedIndex();
	Settings->SetGlobalIlluminationQuality(quality);
	RefreshGeneralGraphics();
}
void UPauseMenuWidget::HandleReflectionQualityChanged(FString SelectedItem, ESelectInfo::Type SelectionType) {
	if (SelectionType == ESelectInfo::Direct) return;
	USonMakasGameUserSettings* Settings = USonMakasGameUserSettings::Get();
	int quality = Combo_YansimaKalitesi->GetSelectedIndex();
	Settings->SetReflectionQuality(quality);
	RefreshGeneralGraphics();
}
void UPauseMenuWidget::HandleAntiAliasingQualityChanged(FString SelectedItem, ESelectInfo::Type SelectionType) {
	if (SelectionType == ESelectInfo::Direct) return;
	USonMakasGameUserSettings* Settings = USonMakasGameUserSettings::Get();
	int quality = Combo_KenarYumusatmaKalitesi->GetSelectedIndex();
	Settings->SetAntiAliasingQuality(quality);
	RefreshGeneralGraphics();
}
void UPauseMenuWidget::HandlePostProcessingQualityChanged(FString SelectedItem, ESelectInfo::Type SelectionType) {
	if (SelectionType == ESelectInfo::Direct) return;
	USonMakasGameUserSettings* Settings = USonMakasGameUserSettings::Get();
	int quality = Combo_SonIslemeKalitesi->GetSelectedIndex();
	Settings->SetPostProcessingQuality(quality);
	RefreshGeneralGraphics();
}
void  UPauseMenuWidget::HandleFoliageQualityChanged(FString SelectedItem, ESelectInfo::Type SelectionType) {
	if (SelectionType == ESelectInfo::Direct) return;
	USonMakasGameUserSettings* Settings = USonMakasGameUserSettings::Get();
	int quality = Combo_BitkiOrtusuKalitesi->GetSelectedIndex();
	Settings->SetFoliageQuality(quality); 
	RefreshGeneralGraphics();
}
void UPauseMenuWidget::HandleBloomChanged(FString SelectedItem, ESelectInfo::Type SelectionType) {
	if (SelectionType == ESelectInfo::Direct) return;
	USonMakasGameUserSettings* Settings = USonMakasGameUserSettings::Get();
	if (Combo_Bloom->GetSelectedIndex() == 0) {
		//bloom kapalı
		Settings->SetBloomEnabled(false);
	}
	else {
		Settings->SetBloomEnabled(true);
	}
}
void UPauseMenuWidget::HandleRayTracingChanged(FString SelectedItem, ESelectInfo::Type SelectionType) {
	if (SelectionType == ESelectInfo::Direct) return;
	USonMakasGameUserSettings* Settings = USonMakasGameUserSettings::Get();
	if (Combo_RayTracing->GetSelectedIndex() == 0) {
		Settings->SetRayTracingEnabled(false);
	}else{
		Settings->SetRayTracingEnabled(true);
	}
}
void UPauseMenuWidget::HandleMotionBlurChanged(float Value) {
	USonMakasGameUserSettings* Settings = USonMakasGameUserSettings::Get();
	Settings->SetMotionBlur(Value);
	Txt_MotionBlurDeger->SetText(FText::AsNumber(FMath::RoundToInt(Value)));
}
void UPauseMenuWidget::HandleGeneralGraphicsChanged(FString SelectedItem, ESelectInfo::Type SelectionType) {
	if (SelectionType == ESelectInfo::Direct) return;
	USonMakasGameUserSettings* Settings = USonMakasGameUserSettings::Get();
	if(Combo_GenelGrafikKalitesi->GetSelectedIndex() == 0){
		Settings->SetViewDistanceQuality(0);
		Combo_GorusMesafesi->SetSelectedIndex(0);
		Settings->SetTextureQuality(0);
		Combo_DokuKalitesi->SetSelectedIndex(0);
		Settings->SetShadowQuality(0);
		Combo_GolgeKalitesi->SetSelectedIndex(0);
		Settings->SetGlobalIlluminationQuality(0);
		Combo_KureselAydinlatmaKalitesi->SetSelectedIndex(0);
		Settings->SetReflectionQuality(0);
		Combo_YansimaKalitesi->SetSelectedIndex(0);
		Settings->SetAntiAliasingQuality(0);
		Combo_KenarYumusatmaKalitesi->SetSelectedIndex(0);
		Settings->SetPostProcessingQuality(0);
		Combo_SonIslemeKalitesi->SetSelectedIndex(0);
		Settings->SetFoliageQuality(0);
		Combo_BitkiOrtusuKalitesi->SetSelectedIndex(0);
	}
	else if (Combo_GenelGrafikKalitesi->GetSelectedIndex() == 1) {
		Settings->SetViewDistanceQuality(1);
		Combo_GorusMesafesi->SetSelectedIndex(1);
		Settings->SetTextureQuality(1);
		Combo_DokuKalitesi->SetSelectedIndex(1);
		Settings->SetShadowQuality(1);
		Combo_GolgeKalitesi->SetSelectedIndex(1);
		Settings->SetGlobalIlluminationQuality(1);
		Combo_KureselAydinlatmaKalitesi->SetSelectedIndex(1);
		Settings->SetReflectionQuality(1);
		Combo_YansimaKalitesi->SetSelectedIndex(1);
		Settings->SetAntiAliasingQuality(1);
		Combo_KenarYumusatmaKalitesi->SetSelectedIndex(1);
		Settings->SetPostProcessingQuality(1);
		Combo_SonIslemeKalitesi->SetSelectedIndex(1);
		Settings->SetFoliageQuality(1);
		Combo_BitkiOrtusuKalitesi->SetSelectedIndex(1);
	}
	else if (Combo_GenelGrafikKalitesi->GetSelectedIndex() == 2) {
		Settings->SetViewDistanceQuality(2);
		Combo_GorusMesafesi->SetSelectedIndex(2);
		Settings->SetTextureQuality(2);
		Combo_DokuKalitesi->SetSelectedIndex(2);
		Settings->SetShadowQuality(2);
		Combo_GolgeKalitesi->SetSelectedIndex(2);
		Settings->SetGlobalIlluminationQuality(2);
		Combo_KureselAydinlatmaKalitesi->SetSelectedIndex(2);
		Settings->SetReflectionQuality(2);
		Combo_YansimaKalitesi->SetSelectedIndex(2);
		Settings->SetAntiAliasingQuality(2);
		Combo_KenarYumusatmaKalitesi->SetSelectedIndex(2);
		Settings->SetPostProcessingQuality(2);
		Combo_SonIslemeKalitesi->SetSelectedIndex(2);
		Settings->SetFoliageQuality(2);
		Combo_BitkiOrtusuKalitesi->SetSelectedIndex(2);
	}
	else if (Combo_GenelGrafikKalitesi->GetSelectedIndex() == 3) {
		Settings->SetViewDistanceQuality(3);
		Combo_GorusMesafesi->SetSelectedIndex(3);
		Settings->SetTextureQuality(3);
		Combo_DokuKalitesi->SetSelectedIndex(3);
		Settings->SetShadowQuality(3);
		Combo_GolgeKalitesi->SetSelectedIndex(3);
		Settings->SetGlobalIlluminationQuality(3);
		Combo_KureselAydinlatmaKalitesi->SetSelectedIndex(3);
		Settings->SetReflectionQuality(3);
		Combo_YansimaKalitesi->SetSelectedIndex(3);
		Settings->SetAntiAliasingQuality(3);
		Combo_KenarYumusatmaKalitesi->SetSelectedIndex(3);
		Settings->SetPostProcessingQuality(3);
		Combo_SonIslemeKalitesi->SetSelectedIndex(3);
		Settings->SetFoliageQuality(3);
		Combo_BitkiOrtusuKalitesi->SetSelectedIndex(3);
	}
}
void UPauseMenuWidget::RefreshGeneralGraphics() {
	if ((Combo_GorusMesafesi->GetSelectedIndex() == Combo_DokuKalitesi->GetSelectedIndex()) &&
		(Combo_GorusMesafesi->GetSelectedIndex() == Combo_GolgeKalitesi->GetSelectedIndex()) &&
		(Combo_GorusMesafesi->GetSelectedIndex() == Combo_KureselAydinlatmaKalitesi->GetSelectedIndex()) &&
		(Combo_GorusMesafesi->GetSelectedIndex() == Combo_YansimaKalitesi->GetSelectedIndex()) &&
		(Combo_GorusMesafesi->GetSelectedIndex() == Combo_KenarYumusatmaKalitesi->GetSelectedIndex()) &&
		(Combo_GorusMesafesi->GetSelectedIndex() == Combo_SonIslemeKalitesi->GetSelectedIndex()) &&
		(Combo_GorusMesafesi->GetSelectedIndex() == Combo_BitkiOrtusuKalitesi->GetSelectedIndex())) {
		
			Combo_GenelGrafikKalitesi->SetSelectedIndex(Combo_GorusMesafesi->GetSelectedIndex());
	}
	else {
		Combo_GenelGrafikKalitesi->SetSelectedIndex(4);
	}
}
int faktöriyel(int number) {}
	if (number <= 1) {
		return 1;
	}
	return number * faktöriyel(number - 1);
}

