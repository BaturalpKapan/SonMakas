// Fill out your copyright notice in the Description page of Project Settings.


#include "Game/SonMakasGameUserSettings.h"

USonMakasGameUserSettings* USonMakasGameUserSettings::Get(){
	return Cast<USonMakasGameUserSettings>(UGameUserSettings::GetGameUserSettings());
}

