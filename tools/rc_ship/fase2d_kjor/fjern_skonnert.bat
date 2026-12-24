@echo off
rem Fjerner den endelige skonnerten (ZZ_RCSkonnert_1/2/3.wd og TwoWorlds2_RCMusket_Skonnert.exe): flytter til RCMusket_backup\fjernet_skonnert. Sletter ingenting.
cd /d "%~dp0"
if not exist "RCMusket_backup\fjernet_skonnert" mkdir "RCMusket_backup\fjernet_skonnert"
call :flytt "WDFiles\Mods\ZZ_RCSkonnert_1.wd"
call :flytt "WDFiles\Mods\ZZ_RCSkonnert_2.wd"
call :flytt "WDFiles\Mods\ZZ_RCSkonnert_3.wd"
call :flytt "TwoWorlds2_RCMusket_Skonnert.exe"
echo Ferdig.
pause
exit /b
:flytt
if not exist "%~1" (echo finnes ikke: %~1 & exit /b)
if exist "RCMusket_backup\fjernet_skonnert\%~nx1" (echo STOPP: finnes allerede i backup, ikke flyttet: %~nx1 & exit /b)
move "%~1" "RCMusket_backup\fjernet_skonnert\" >nul && echo flyttet: %~1
exit /b
