@echo off
rem Angrer runde 19 (TW2s HUD viser skipet): legger tilbake exe og skip.ini slik de var før. Sletter ingenting; de nye flyttes til RCMusket_backup\Skonnert_runde19
cd /d "%~dp0"
set M=RCMusket_backup\Skonnert_runde19
set B=RCMusket_backup\Skonnert_foer_runde19
if not exist "%B%\TwoWorlds2_RCMusket_Skonnert.exe" goto feil
if not exist "%B%\skip.ini" goto feil
if not exist "%M%" mkdir "%M%"
move /y "TwoWorlds2_RCMusket_Skonnert.exe" "%M%\" || goto feil
move /y "RCMusket\skip.ini" "%M%\" || goto feil
copy /y "%B%\TwoWorlds2_RCMusket_Skonnert.exe" . || goto feil
copy /y "%B%\skip.ini" "RCMusket\" || goto feil
echo Ferdig: versjonen fra før runde 19 er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
