@echo off
rem Angrer runde 24f (handelsvindu med space): legger tilbake exe fra runde 24e. Sletter ingenting; den nye flyttes til RCMusket_backup\Skonnert_runde24f
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde24f
set B=RCMusket_backup\Skonnert_runde24e_inst
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" . || goto feil
echo Ferdig: runde 24e er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
