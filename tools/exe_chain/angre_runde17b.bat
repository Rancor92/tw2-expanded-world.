@echo off
rem Angrer runde 17b (piltaster for kamerazoom): legger tilbake exe og skip.ini fra runde 17. Sletter ingenting; de nye flyttes til RCMusket_backup\Skonnert_runde17b
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde17b
set B=RCMusket_backup\Skonnert_runde17_inst
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
move /y "RCMusket\skip.ini" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" . || goto feil
copy /y "%B%\skip.ini" "RCMusket\" || goto feil
echo Ferdig: runde 17 er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
