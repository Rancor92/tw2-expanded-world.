@echo off
rem Fjerner test-exe med sektorkant-sperre med lyd (TwoWorlds2_RCMusket_RF14_exit40_kant2.exe). Flytter til RCMusket_backup\fjernet_kant2, sletter ingenting.
cd /d "%~dp0"
if not exist "RCMusket_backup\fjernet_kant2" mkdir "RCMusket_backup\fjernet_kant2"
for %%F in ("TwoWorlds2_RCMusket_RF14_exit40_kant2.exe") do call :flytt %%F
echo Ferdig.
pause
exit /b
:flytt
if not exist "%~1" (echo finnes ikke: %~1 & exit /b)
if exist "RCMusket_backup\fjernet_kant2\%~nx1" (echo STOPP: finnes allerede i backup, ikke flyttet: %~nx1 & exit /b)
move "%~1" "RCMusket_backup\fjernet_kant2\" >nul && echo flyttet: %~1
exit /b
