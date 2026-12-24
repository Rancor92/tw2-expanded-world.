@echo off
rem Fase 2d: fjerner testpakken med skonnert-variant 11 (rettede undervant) (flytter til RCMusket_backup\fjernet_test9zq, sletter ingenting).
cd /d "%~dp0"
if not exist "RCMusket_backup\fjernet_test9zq" mkdir "RCMusket_backup\fjernet_test9zq"
for %%F in ("WDFiles\Mods\ZZ_RCIsland_test9zq_vant.wd") do call :flytt %%F
echo Ferdig.
pause
exit /b
:flytt
if not exist "%~1" (echo finnes ikke: %~1 & exit /b)
if exist "RCMusket_backup\fjernet_test9zq\%~nx1" (echo STOPP: finnes allerede i backup, ikke flyttet: %~nx1 & exit /b)
move "%~1" "RCMusket_backup\fjernet_test9zq\" >nul && echo flyttet: %~1
exit /b
