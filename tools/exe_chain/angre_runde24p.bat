@echo off
rem Angrer runde 24p (pakker x100 og x5): legger tilbake ZZ_RCVendor_1.wd fra 24o. Sletter ingenting; den nye flyttes til RCMusket_backup\Skonnert_runde24p
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde24p
set B=RCMusket_backup\Skonnert_runde24o_inst
if not exist "%B%\ZZ_RCVendor_1.wd" goto feil
if not exist "%M%" mkdir "%M%"
move /y "WDFiles\Mods\ZZ_RCVendor_1.wd" "%M%\" || goto feil
copy /y "%B%\ZZ_RCVendor_1.wd" "WDFiles\Mods\" || goto feil
echo Ferdig: vendor-pakka fra 24o er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
