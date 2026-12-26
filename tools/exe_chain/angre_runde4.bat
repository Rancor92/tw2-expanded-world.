@echo off
rem Angrer runde 4: legger tilbake runde 3. Sletter ingenting, de nye filene flyttes til RCMusket_backup\Skonnert_runde4
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde4
set B=RCMusket_backup\Skonnert_runde3
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%B%\skiplyd.bin" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
if exist "RCMusket\skiplyd.bin" move /y "RCMusket\skiplyd.bin" "%M%\"
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" "." || goto feil
copy /y "%B%\skiplyd.bin" "RCMusket\" || goto feil
echo Ferdig: runde 3 er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
