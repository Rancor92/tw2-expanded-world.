@echo off
rem Angrer runde 9: legger tilbake runde 8. Sletter ingenting, de nye filene flyttes til RCMusket_backup\Skonnert_runde9
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde9
set B=RCMusket_backup\Skonnert_runde8_exe
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" "." || goto feil
echo Ferdig: runde 8 er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
