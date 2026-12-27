@echo off
rem Angrer runde 18c (HUD-plass og gjennomsiktighet): legger tilbake exe, ZZ_RCSkonnert_1.wd og skip.ini fra runde 18b. Sletter ingenting; de nye flyttes til RCMusket_backup\Skonnert_runde18c
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde18c
set B=RCMusket_backup\Skonnert_runde18b_inst
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%B%\ZZ_RCSkonnert_1.wd" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
move /y "WDFiles\Mods\ZZ_RCSkonnert_1.wd" "%M%\" || goto feil
move /y "RCMusket\skip.ini" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" . || goto feil
copy /y "%B%\ZZ_RCSkonnert_1.wd" "WDFiles\Mods\" || goto feil
copy /y "%B%\skip.ini" "RCMusket\" || goto feil
echo Ferdig: runde 18b er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
