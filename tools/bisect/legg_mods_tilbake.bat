@echo off
rem Legger mod-pakkene tilbake fra RCMusket_backup\mods_parkert til WDFiles\Mods. Sletter ingenting.
cd /d "%~dp0"
set P=RCMusket_backup\mods_parkert
if not exist "%P%\*.wd" goto feil
move /y "%P%\*.wd" "WDFiles\Mods\" || goto feil
echo Ferdig: mod-pakkene er tilbake i WDFiles\Mods.
pause
exit /b 0
:feil
echo Fant ingen parkerte pakker, eller noe gikk galt. Ingenting er slettet.
pause
