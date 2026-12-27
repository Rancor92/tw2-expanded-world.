@echo off
rem Angrer runde 19b (riktig helsekule for skipet): legger tilbake exe fra runde 19. Sletter ingenting; den nye flyttes til RCMusket_backup\Skonnert_runde19b
rem (angre_runde19.bat tar deg videre tilbake til før runde 19)
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde19b
set B=RCMusket_backup\Skonnert_runde19_inst
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" . || goto feil
echo Ferdig: runde 19 er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
