@echo off
setlocal
set "SONMAKAS_PROJECT_ROOT=%~dp0.."
if not exist "%SONMAKAS_PROJECT_ROOT%\SonMakas.uproject" set "SONMAKAS_PROJECT_ROOT=C:\Users\TR\Desktop\UnrealProjects\SonMakas"
if not exist "%SONMAKAS_PROJECT_ROOT%\SonMakas.uproject" goto missing_project
cd /d "%SONMAKAS_PROJECT_ROOT%"
if not exist "Scripts\HalkaAg\apply_map.py" goto missing_script
echo Proje: %CD%
tasklist /FI "IMAGENAME eq UnrealEditor.exe" 2>NUL | find /I "UnrealEditor.exe" >NUL
if not errorlevel 1 (
 echo Once Unreal Editor'deki degisikliklerini kaydet ve editoru kapat.
 pause
 exit /b 1
)
if not exist "Saved\Logs" mkdir "Saved\Logs"
if exist "Saved\Logs\HalkaAg_Apply.log" copy /Y "Saved\Logs\HalkaAg_Apply.log" "Saved\Logs\HalkaAg_Apply.previous.log" >NUL
>"Saved\Logs\HalkaAg_Apply.log" echo Halka ag uygulamasi baslatiliyor.
rem Landscape duplication requires the full editor, not PythonScriptCommandlet.
"D:\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%CD%\SonMakas.uproject" -ExecutePythonScript="%CD%\Scripts\HalkaAg\apply_map.py" -EnablePlugins=PythonScriptPlugin -unattended -nop4 -nosplash -nosound -nullrhi -abslog="%CD%\Saved\Logs\HalkaAg_Apply.log"
if errorlevel 1 goto failed
findstr /C:"NETWORK_APPLY_VERIFY_OK" "Saved\Logs\HalkaAg_Apply.log" >NUL
if errorlevel 1 goto failed
echo HARITA GUNCELLENDI VE YENIDEN YUKLENEREK DOGRULANDI.
echo Content/Maps/TrainStatiton_Halka haritasini acabilirsin.
pause
exit /b 0
:failed
echo ISLEM TAMAMLANAMADI. Saved/Logs/HalkaAg_Apply.log dosyasini kontrol et.
pause
exit /b 1
:missing_project
echo PROJE BULUNAMADI: %SONMAKAS_PROJECT_ROOT%\SonMakas.uproject
pause
exit /b 1
:missing_script
echo BETIK BULUNAMADI: %CD%\Scripts\HalkaAg\apply_map.py
pause
exit /b 1
