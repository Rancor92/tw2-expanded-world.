@echo off
rem Angrer runde 24l (dirker som kontroll): legger tilbake ZZ_RCVendor_1.wd og skip.ini fra 24k. Sletter ingenting; de nye flyttes til RCMusket_backup\Skonnert_runde24l
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde24l
set B=RCMusket_backup\Skonnert_runde24k_inst
if not exist "%B%\ZZ_RCVendor_1.wd" goto feil
if not exist "%B%\skip.ini" goto feil
if not exist "%M%" mkdir "%M%"
move /y "WDFiles\Mods\ZZ_RCVendor_1.wd" "%M%\" || goto feil
move /y "RCMusket\skip.ini" "%M%\" || goto feil
copy /y "%B%\ZZ_RCVendor_1.wd" "WDFiles\Mods\" || goto feil
copy /y "%B%\skip.ini" "RCMusket\" || goto feil
echo Ferdig: 24k er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
