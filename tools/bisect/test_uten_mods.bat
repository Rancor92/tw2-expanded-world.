@echo off
rem Test (Rancor 28.12, krasj i Bayan): flytter ALLE mod-pakker (WDFiles\Mods\*.wd) til RCMusket_backup\mods_parkert. Sletter ingenting.
rem Start deretter vanlig TwoWorlds2.exe og last lagringen i Bayan. Legg tilbake med legg_mods_tilbake.bat.
cd /d "%~dp0"
set P=RCMusket_backup\mods_parkert
if not exist "%P%" mkdir "%P%"
move /y "WDFiles\Mods\*.wd" "%P%\" || goto feil
echo Ferdig: mod-pakkene ligger i %P%. Start TwoWorlds2.exe og last lagringen i Bayan.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
