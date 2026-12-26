@echo off
rem Angrer runde 6: legger tilbake runde 5. Sletter ingenting, de nye filene flyttes til RCMusket_backup\Skonnert_runde6
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde6
set B=RCMusket_backup\Skonnert_runde5_exe
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
if exist "WDFiles\Mods\ZZ_RCSkonnert_6.wd" move /y "WDFiles\Mods\ZZ_RCSkonnert_6.wd" "%M%\"
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" "." || goto feil
echo Ferdig: runde 5 er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
