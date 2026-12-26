@echo off
rem Angrer runde 14 (sterkere muskettpirat): legger tilbake exe og piratpakke fra foer. Sletter ingenting, de nye filene flyttes til RCMusket_backup\Skonnert_runde14
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde14
set B=RCMusket_backup\Skonnert_runde13b
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%B%\ZZ_RCPirat_1.wd" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
move /y "WDFiles\Mods\ZZ_RCPirat_1.wd" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" "." || goto feil
copy /y "%B%\ZZ_RCPirat_1.wd" "WDFiles\Mods\" || goto feil
echo Ferdig: runde 13 er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
