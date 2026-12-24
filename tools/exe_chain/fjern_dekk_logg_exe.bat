@echo off
rem Fase 3: fjerner test-exe med DEKK-aktoer og logg (TwoWorlds2_RCMusket_RF14_exit40_dekk_logg.exe). Flytter til RCMusket_backup\fjernet_dekk_logg, sletter ingenting.
cd /d "%~dp0"
if not exist "RCMusket_backup\fjernet_dekk_logg" mkdir "RCMusket_backup\fjernet_dekk_logg"
for %%F in ("TwoWorlds2_RCMusket_RF14_exit40_dekk_logg.exe" "dekk_logg.txt") do call :flytt %%F
echo Ferdig.
pause
exit /b
:flytt
if not exist "%~1" (echo finnes ikke: %~1 & exit /b)
if exist "RCMusket_backup\fjernet_dekk_logg\%~nx1" (echo STOPP: finnes allerede i backup, ikke flyttet: %~nx1 & exit /b)
move "%~1" "RCMusket_backup\fjernet_dekk_logg\" >nul && echo flyttet: %~1
exit /b
