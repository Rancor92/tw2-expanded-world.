@echo off
rem Fase 2d: fjerner testpakken for den styrbare skonnerten (flytter til RCMusket_backup\fjernet_test9z, sletter ingenting).
cd /d "%~dp0"
if not exist "RCMusket_backup\fjernet_test9z" mkdir "RCMusket_backup\fjernet_test9z"
for %%F in ("WDFiles\Mods\ZZ_RCIsland_test9z_kjorbar_1.wd" "WDFiles\Mods\ZZ_RCIsland_test9z_kjorbar_2.wd" "WDFiles\Mods\ZZ_RCIsland_test9z_kjorbar_3.wd") do call :flytt %%F
echo Ferdig.
pause
exit /b
:flytt
if not exist "%~1" (echo finnes ikke: %~1 & exit /b)
if exist "RCMusket_backup\fjernet_test9z\%~nx1" (echo STOPP: finnes allerede i backup, ikke flyttet: %~nx1 & exit /b)
move "%~1" "RCMusket_backup\fjernet_test9z\" >nul && echo flyttet: %~1
exit /b
