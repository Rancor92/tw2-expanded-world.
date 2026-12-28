@echo off
rem Angrer runde 24h (varer + butikktype): legger tilbake exe fra runde 24g. Sletter ingenting; den nye flyttes til RCMusket_backup\Skonnert_runde24h
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde24h
set B=RCMusket_backup\Skonnert_runde24g_inst
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" . || goto feil
echo Ferdig: runde 24g er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
