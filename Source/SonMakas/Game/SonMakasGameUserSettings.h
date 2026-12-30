// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameUserSettings.h"
#include "SonMakasGameUserSettings.generated.h"

/**
 * 
 */
UCLASS()
class SONMAKAS_API USonMakasGameUserSettings : public UGameUserSettings
{
	GENERATED_BODY()
private:
	UPROPERTY(Config) 
	float Brightness = 2.2f;
	UPROPERTY(Config)
	float Contrast = 1.f;
	UPROPERTY(Config)
	float BlackHDRLevel = -4.f;
	UPROPERTY(Config)
	float WhiteHDRLevel = 1.f;
	UPROPERTY(Config) 
	bool bBloomEnabled = true;
	UPROPERTY(Config)
	bool bRayTracingEnabled = false;
	UPROPERTY(Config)
	float MotionBlur = 0.f;

public:
	float GetBrigtness() { return Brightness; }
	void SetBrigtness(float Bright) { Brightness = Bright; }
	float GetContrast() { return Contrast; }
	void SetContrast(float contrast) { Contrast = contrast; }
	float GetBlackHDRLevel() { return BlackHDRLevel; }
	void SetBlackHDRLevel(float blackHDR) { BlackHDRLevel = blackHDR; }
	float GetWhiteHDRLevel() { return WhiteHDRLevel; }
	void SetWhiteHDRLevel(float whiteHDR) { WhiteHDRLevel = whiteHDR; }
	bool GetBloomEnabled() { return bBloomEnabled; }
	void SetBloomEnabled(bool bloom) { bBloomEnabled = bloom; }
	bool IsRayTracingEnabled() { return bRayTracingEnabled; }
	void SetRayTracingEnabled(bool rayTracing) { bRayTracingEnabled = rayTracing; }
	float GetMotionBlur() { return MotionBlur; }
	void SetMotionBlur(float MB) { MotionBlur = MB; }
	
	static USonMakasGameUserSettings* Get();
		
};
