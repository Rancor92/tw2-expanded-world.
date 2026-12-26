@echo off
rem Angrer runde 7: legger tilbake runde 6. Sletter ingenting, de nye filene flyttes til RCMusket_backup\Skonnert_runde7
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde7
set B=RCMusket_backup\Skonnert_runde6_exe
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" "." || goto feil
echo Ferdig: runde 6 er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
