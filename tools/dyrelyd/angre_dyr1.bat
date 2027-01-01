@echo off
rem Angrer dyr1 (RC-lyder til papegoye og krabber): flytter de fire nye filene til RCMusket_backup\dyr1_angret. Sletter ingenting.
cd /d "%~dp0..\.."
set M=RCMusket_backup\dyr1_angret
if not exist "%M%" mkdir "%M%"
move /y "WDFiles\Mods\ZZ_RCDyr_1.wd" "%M%\" || goto feil
move /y "SOUNDDATA\RCDyr.idx" "%M%\" || goto feil
move /y "SOUNDDATA\RCDyr.idx.asncdat" "%M%\" || goto feil
move /y "SOUNDDATA\RCDyr.idx.database" "%M%\" || goto feil
echo Ferdig: dyr1 er tatt ut.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
