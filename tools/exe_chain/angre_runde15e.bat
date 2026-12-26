@echo off
rem Angrer runde 15e (lysende lanterneglass): legger tilbake ZZ_RCSkonnert_1.wd fra runde 15. Sletter ingenting; den nye flyttes til RCMusket_backup\Skonnert_runde15e
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde15e
set B=RCMusket_backup\Skonnert_runde15d_inst
if not exist "%B%\ZZ_RCSkonnert_1.wd" goto feil
if not exist "%M%" mkdir "%M%"
move /y "WDFiles\Mods\ZZ_RCSkonnert_1.wd" "%M%\" || goto feil
copy /y "%B%\ZZ_RCSkonnert_1.wd" "WDFiles\Mods\" || goto feil
echo Ferdig: runde 15d er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
