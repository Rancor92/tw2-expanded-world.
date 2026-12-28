@echo off
rem Angrer runde 24g (butikktype 50 og varetabell): legger tilbake exe og ZZ_RCVendor_1.wd fra runde 24f. Sletter ingenting; de nye flyttes til RCMusket_backup\Skonnert_runde24g
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde24g
set B=RCMusket_backup\Skonnert_runde24f_inst
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%B%\ZZ_RCVendor_1.wd" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
move /y "WDFiles\Mods\ZZ_RCVendor_1.wd" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" . || goto feil
copy /y "%B%\ZZ_RCVendor_1.wd" "WDFiles\Mods\" || goto feil
echo Ferdig: runde 24f er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
