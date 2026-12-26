@echo off
rem Angrer runde 13: legger tilbake exe, skip og mannskap fra foer. Sletter ingenting, de nye filene flyttes til RCMusket_backup\Skonnert_runde13
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde13
set B=RCMusket_backup\Skonnert_runde12
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%B%\ZZ_RCSkonnert_1.wd" goto feil
if not exist "%B%\ZZ_RCSkonnert_6.wd" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
move /y "WDFiles\Mods\ZZ_RCSkonnert_1.wd" "%M%\" || goto feil
move /y "WDFiles\Mods\ZZ_RCSkonnert_6.wd" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" "." || goto feil
copy /y "%B%\ZZ_RCSkonnert_1.wd" "WDFiles\Mods\" || goto feil
copy /y "%B%\ZZ_RCSkonnert_6.wd" "WDFiles\Mods\" || goto feil
echo Ferdig: runde 12 er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
