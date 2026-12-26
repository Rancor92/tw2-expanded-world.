@echo off
rem Angrer runde 11: legger tilbake runde 10 (exe og animasjonspakke). Sletter ingenting, de nye filene flyttes til RCMusket_backup\Skonnert_runde11
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde11
set B=RCMusket_backup\Skonnert_runde10
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%B%\ZZ_RCSkonnert_5.wd" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
move /y "WDFiles\Mods\ZZ_RCSkonnert_5.wd" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" "." || goto feil
copy /y "%B%\ZZ_RCSkonnert_5.wd" "WDFiles\Mods\" || goto feil
echo Ferdig: runde 10 er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
