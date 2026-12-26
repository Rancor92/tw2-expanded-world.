@echo off
rem Angrer fiendeskip runde 3: legger tilbake runde 2b. Sletter ingenting, de nye filene flyttes til RCMusket_backup\Skonnert_fiende3
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_fiende3
set B=RCMusket_backup\Skonnert_fiende2b
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%B%\ZZ_RCSkonnert_1.wd" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
move /y "WDFiles\Mods\ZZ_RCSkonnert_1.wd" "%M%\" || goto feil
if exist "WDFiles\Mods\ZZ_RCSkonnert_4.wd" move /y "WDFiles\Mods\ZZ_RCSkonnert_4.wd" "%M%\"
if exist "RCMusket\skiplyd.bin" move /y "RCMusket\skiplyd.bin" "%M%\"
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" "." || goto feil
copy /y "%B%\ZZ_RCSkonnert_1.wd" "WDFiles\Mods\" || goto feil
echo Ferdig: runde 2b er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
