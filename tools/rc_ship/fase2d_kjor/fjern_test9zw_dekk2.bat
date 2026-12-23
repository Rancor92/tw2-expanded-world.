@echo off
rem Fase 2d: fjerner testpakken med skonnert-variant 05 (dekk med hindringer) (flytter til RCMusket_backup\fjernet_test9zw, sletter ingenting).
cd /d "%~dp0"
if not exist "RCMusket_backup\fjernet_test9zw" mkdir "RCMusket_backup\fjernet_test9zw"
for %%F in ("WDFiles\Mods\ZZ_RCIsland_test9zw_dekk2.wd") do call :flytt %%F
echo Ferdig.
pause
exit /b
:flytt
if not exist "%~1" (echo finnes ikke: %~1 & exit /b)
if exist "RCMusket_backup\fjernet_test9zw\%~nx1" (echo STOPP: finnes allerede i backup, ikke flyttet: %~nx1 & exit /b)
move "%~1" "RCMusket_backup\fjernet_test9zw\" >nul && echo flyttet: %~1
exit /b
