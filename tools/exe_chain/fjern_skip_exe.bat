@echo off
rem Fjerner test-exe med skipsstyring (fart, sving, revers) + sektorkant-sperre med lyd (TwoWorlds2_RCMusket_RF14_skip.exe). Flytter til RCMusket_backup\fjernet_skip, sletter ingenting.
cd /d "%~dp0"
if not exist "RCMusket_backup\fjernet_skip" mkdir "RCMusket_backup\fjernet_skip"
for %%F in ("TwoWorlds2_RCMusket_RF14_skip.exe") do call :flytt %%F
echo Ferdig.
pause
exit /b
:flytt
if not exist "%~1" (echo finnes ikke: %~1 & exit /b)
if exist "RCMusket_backup\fjernet_skip\%~nx1" (echo STOPP: finnes allerede i backup, ikke flyttet: %~nx1 & exit /b)
move "%~1" "RCMusket_backup\fjernet_skip\" >nul && echo flyttet: %~1
exit /b
