@echo off
rem Angrer runde 15 (lanterner): legger tilbake exe og ZZ_RCSkonnert_1.wd fra runde 14. Sletter ingenting; de nye filene flyttes til RCMusket_backup\Skonnert_runde15
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde15
set B=RCMusket_backup\Skonnert_runde14
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%B%\ZZ_RCSkonnert_1.wd" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
move /y "WDFiles\Mods\ZZ_RCSkonnert_1.wd" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" "." || goto feil
copy /y "%B%\ZZ_RCSkonnert_1.wd" "WDFiles\Mods\" || goto feil
echo Ferdig: runde 14 er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
