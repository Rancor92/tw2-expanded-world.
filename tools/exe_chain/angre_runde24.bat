@echo off
rem Angrer runde 24 (skipshandler): legger tilbake exe og skip.ini fra runde 23 og tar ZZ_RCVendor_1.wd ut av Mods. Sletter ingenting; de nye flyttes til RCMusket_backup\Skonnert_runde24
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde24
set B=RCMusket_backup\Skonnert_runde23_inst
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
move /y "RCMusket\skip.ini" "%M%\" || goto feil
if exist "WDFiles\Mods\ZZ_RCVendor_1.wd" move /y "WDFiles\Mods\ZZ_RCVendor_1.wd" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" . || goto feil
copy /y "%B%\skip.ini" "RCMusket\" || goto feil
echo Ferdig: runde 23 er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
