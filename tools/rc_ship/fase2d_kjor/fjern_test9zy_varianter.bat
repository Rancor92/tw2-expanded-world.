@echo off
rem Fase 2d: fjerner diagnosepakken med skonnert-variant 02 og 03 (flytter til RCMusket_backup\fjernet_test9zy, sletter ingenting).
cd /d "%~dp0"
if not exist "RCMusket_backup\fjernet_test9zy" mkdir "RCMusket_backup\fjernet_test9zy"
for %%F in ("WDFiles\Mods\ZZ_RCIsland_test9zy_varianter.wd") do call :flytt %%F
echo Ferdig.
pause
exit /b
:flytt
if not exist "%~1" (echo finnes ikke: %~1 & exit /b)
if exist "RCMusket_backup\fjernet_test9zy\%~nx1" (echo STOPP: finnes allerede i backup, ikke flyttet: %~nx1 & exit /b)
move "%~1" "RCMusket_backup\fjernet_test9zy\" >nul && echo flyttet: %~1
exit /b
