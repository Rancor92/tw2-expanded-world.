@echo off
rem Angrer runde 20 (helten kan dø om bord): legger tilbake exe fra runde 19c. Sletter ingenting; den nye flyttes til RCMusket_backup\Skonnert_runde20
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde20
set B=RCMusket_backup\Skonnert_runde19c_inst
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" . || goto feil
echo Ferdig: runde 19c er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
