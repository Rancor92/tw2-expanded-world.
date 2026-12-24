@echo off
rem Fase 2d: fjerner testpakken med skonnert-variant 10 (06 med rotasjoner skrevet uavhengig av lesemaate) (flytter til RCMusket_backup\fjernet_test9zr, sletter ingenting).
cd /d "%~dp0"
if not exist "RCMusket_backup\fjernet_test9zr" mkdir "RCMusket_backup\fjernet_test9zr"
for %%F in ("WDFiles\Mods\ZZ_RCIsland_test9zr_kanon.wd") do call :flytt %%F
echo Ferdig.
pause
exit /b
:flytt
if not exist "%~1" (echo finnes ikke: %~1 & exit /b)
if exist "RCMusket_backup\fjernet_test9zr\%~nx1" (echo STOPP: finnes allerede i backup, ikke flyttet: %~nx1 & exit /b)
move "%~1" "RCMusket_backup\fjernet_test9zr\" >nul && echo flyttet: %~1
exit /b
