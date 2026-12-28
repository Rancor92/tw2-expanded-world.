@echo off
rem Angrer runde 24k (butikktype i skip.ini): legger tilbake exe og skip.ini fra 24j. Sletter ingenting; de nye flyttes til RCMusket_backup\Skonnert_runde24k
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde24k
set B=RCMusket_backup\Skonnert_runde24j_inst
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%B%\skip.ini" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
move /y "RCMusket\skip.ini" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" . || goto feil
copy /y "%B%\skip.ini" "RCMusket\" || goto feil
echo Ferdig: 24j er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
