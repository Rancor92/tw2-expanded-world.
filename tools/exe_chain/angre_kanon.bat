@echo off
rem Angrer kanon-versjonen: flytter TwoWorlds2_RCMusket_Skonnert.exe (med kanoner) til RCMusket_backup\angret_kanon og legger
rem tilbake versjonen uten kanoner fra RCMusket_backup\Skonnert_foer_kanon. Sletter ingenting.
cd /d "%~dp0"
if not exist "RCMusket_backup\Skonnert_foer_kanon\TwoWorlds2_RCMusket_Skonnert.exe" (echo STOPP: backup mangler, ingenting er endret & pause & exit /b)
if not exist "RCMusket_backup\angret_kanon" mkdir "RCMusket_backup\angret_kanon"
if exist "RCMusket_backup\angret_kanon\TwoWorlds2_RCMusket_Skonnert.exe" (echo STOPP: finnes allerede i angret_kanon, ingenting er endret & pause & exit /b)
move "TwoWorlds2_RCMusket_Skonnert.exe" "RCMusket_backup\angret_kanon\" >nul && move "RCMusket_backup\Skonnert_foer_kanon\TwoWorlds2_RCMusket_Skonnert.exe" "." >nul && echo Ferdig: versjonen uten kanoner er tilbake.
pause
