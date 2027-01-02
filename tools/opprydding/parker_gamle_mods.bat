@echo off
rem Gir RCMusket_backup\opprydding_2026-12-24\WDFiles nytt navn (WDFiles_parkert), slik at spillet ikke laster de gamle testoy-arkivene derfra.
rem Sletter ingenting. Angres med angre_parker_gamle_mods.bat.
cd /d "%~dp0"
if not exist "RCMusket_backup\opprydding_2026-12-24\WDFiles" goto feil
if exist "RCMusket_backup\opprydding_2026-12-24\WDFiles_parkert" goto feil
ren "RCMusket_backup\opprydding_2026-12-24\WDFiles" "WDFiles_parkert" || goto feil
echo Ferdig: de gamle testoy-arkivene lastes ikke lenger.
pause
exit /b 0
:feil
echo Noe gikk galt (finnes mappa, eller er den allerede parkert? Er spillet lukket?). Ingenting er slettet.
pause
