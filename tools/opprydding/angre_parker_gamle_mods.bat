@echo off
rem Angrer parker_gamle_mods.bat: gir WDFiles_parkert tilbake navnet WDFiles. Sletter ingenting.
cd /d "%~dp0"
if not exist "RCMusket_backup\opprydding_2026-12-24\WDFiles_parkert" goto feil
ren "RCMusket_backup\opprydding_2026-12-24\WDFiles_parkert" "WDFiles" || goto feil
echo Ferdig: mappa heter WDFiles igjen.
pause
exit /b 0
:feil
echo Noe gikk galt. Ingenting er slettet.
pause
