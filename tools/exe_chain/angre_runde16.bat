@echo off
rem Angrer runde 16 (fiendeskip i nabosektor, sunkne skip fjernes): legger tilbake exe og skip.ini fra runde 15. Sletter ingenting; de nye flyttes til RCMusket_backup\Skonnert_runde16
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde16
set B=RCMusket_backup\Skonnert_runde15_exe
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
move /y "RCMusket\skip.ini" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" . || goto feil
copy /y "%B%\skip.ini" "RCMusket\" || goto feil
echo Ferdig: runde 15 er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
