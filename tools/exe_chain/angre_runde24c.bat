@echo off
rem Angrer runde 24c (handelsvinduet åpnes): legger tilbake exe fra runde 24b. Sletter ingenting; den nye flyttes til RCMusket_backup\Skonnert_runde24c
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde24c
set B=RCMusket_backup\Skonnert_runde24b_inst
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" . || goto feil
echo Ferdig: runde 24b er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
