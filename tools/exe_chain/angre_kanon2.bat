@echo off
rem Angrer kanoner runde 2: flytter exe-en og ZZ_RCSkonnert_1.wd (3 kanoner per side) til RCMusket_backup\angret_kanon2 og legger
rem tilbake runde 1 (1 kanon per side) fra RCMusket_backup\Skonnert_kanon1. Sletter ingenting.
cd /d "%~dp0"
if not exist "RCMusket_backup\Skonnert_kanon1\TwoWorlds2_RCMusket_Skonnert.exe" (echo STOPP: backup mangler, ingenting er endret & pause & exit /b)
if not exist "RCMusket_backup\Skonnert_kanon1\ZZ_RCSkonnert_1.wd" (echo STOPP: backup mangler, ingenting er endret & pause & exit /b)
if exist "RCMusket_backup\angret_kanon2" (echo STOPP: RCMusket_backup\angret_kanon2 finnes allerede, ingenting er endret & pause & exit /b)
mkdir "RCMusket_backup\angret_kanon2"
move "TwoWorlds2_RCMusket_Skonnert.exe" "RCMusket_backup\angret_kanon2\" >nul
move "WDFiles\Mods\ZZ_RCSkonnert_1.wd" "RCMusket_backup\angret_kanon2\" >nul
move "RCMusket_backup\Skonnert_kanon1\TwoWorlds2_RCMusket_Skonnert.exe" "." >nul
move "RCMusket_backup\Skonnert_kanon1\ZZ_RCSkonnert_1.wd" "WDFiles\Mods\" >nul
echo Ferdig: runde 1 (1 kanon per side) er tilbake.
pause
