@echo off
rem Angrer runde 22 (mannskap fjernes ved synking, helsekula viser heltens helse): legger tilbake exe fra runde 21b. Sletter ingenting; den nye flyttes til RCMusket_backup\Skonnert_runde22
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde22
set B=RCMusket_backup\Skonnert_runde21b_inst
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" . || goto feil
echo Ferdig: runde 21b er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
