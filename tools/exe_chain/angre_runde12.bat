@echo off
rem Angrer runde 12: legger tilbake animasjonspakken fra runde 11. Sletter ingenting, den nye flyttes til RCMusket_backup\Skonnert_runde12
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde12
set B=RCMusket_backup\Skonnert_runde11_wd5
if not exist "%B%\ZZ_RCSkonnert_5.wd" goto feil
if not exist "%M%" mkdir "%M%"
move /y "WDFiles\Mods\ZZ_RCSkonnert_5.wd" "%M%\" || goto feil
copy /y "%B%\ZZ_RCSkonnert_5.wd" "WDFiles\Mods\" || goto feil
echo Ferdig: runde 11 er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
