@echo off
rem Fase 2c: fjerner testpakken for skonnerten igjen (flytter filene til RCMusket_backup\fjernet_test9, sletter ingenting).
rem Overskriver aldri: finnes en fil med samme navn i backup-mappa fra foer, blir den liggende og filen flyttes ikke.
cd /d "%~dp0"
if not exist "RCMusket_backup\fjernet_test9" mkdir "RCMusket_backup\fjernet_test9"
for %%F in ("WDFiles\Mods\ZZ_RCIsland_test9_skonnert_1.wd" "WDFiles\Mods\ZZ_RCIsland_test9_skonnert_2.wd" "WDFiles\Mods\ZZ_RCIsland_test9_skonnert_3.wd" "TwoWorlds2_RCMusket_RF14.exe") do call :flytt %%F
echo Ferdig.
pause
exit /b
:flytt
if not exist "%~1" (echo finnes ikke: %~1 & exit /b)
if exist "RCMusket_backup\fjernet_test9\%~nx1" (echo STOPP: finnes allerede i backup, ikke flyttet: %~nx1 & exit /b)
move "%~1" "RCMusket_backup\fjernet_test9\" >nul && echo flyttet: %~1
exit /b
