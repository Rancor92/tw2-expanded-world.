@echo off
rem Angrer runde 5: legger tilbake runde 4. Sletter ingenting, de nye filene flyttes til RCMusket_backup\Skonnert_runde5
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde5
set B=RCMusket_backup\Skonnert_runde4_exe
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
if exist "WDFiles\Mods\ZZ_RCSkonnert_5.wd" move /y "WDFiles\Mods\ZZ_RCSkonnert_5.wd" "%M%\"
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" "." || goto feil
echo Ferdig: runde 4 er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
