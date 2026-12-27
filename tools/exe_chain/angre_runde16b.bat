@echo off
rem Angrer runde 16b (vannsprut rundt skroget): legger tilbake exe fra runde 16 og ZZ_RCSkonnert_1.wd fra runde 15f. Sletter ingenting; de nye flyttes til RCMusket_backup\Skonnert_runde16b
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde16b
set B=RCMusket_backup\Skonnert_runde16a
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%B%\ZZ_RCSkonnert_1.wd" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
move /y "WDFiles\Mods\ZZ_RCSkonnert_1.wd" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" . || goto feil
copy /y "%B%\ZZ_RCSkonnert_1.wd" "WDFiles\Mods\" || goto feil
echo Ferdig: runde 16 (uten sprut) er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
