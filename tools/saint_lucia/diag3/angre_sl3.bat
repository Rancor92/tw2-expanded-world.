@echo off
rem Angrer sl3 (diagnose): flytter ZZ_EWDiag_1.wd ut og legger sl2-utgaven av ZZ_EWStLucia_1.wd tilbake. Sletter ingenting.
rem (sl2 angres videre med RCMusket_backup\sl2_inst\angre_sl2.bat.)
cd /d "%~dp0..\.."
set B=RCMusket_backup\sl3_inst
set M=RCMusket_backup\sl3_angret
if not exist "%B%\ZZ_EWStLucia_1.wd" goto feil
if not exist "%M%" mkdir "%M%"
move /y "WDFiles\Mods\ZZ_EWDiag_1.wd" "%M%\" || goto feil
move /y "WDFiles\Mods\ZZ_EWStLucia_1.wd" "%M%\" || goto feil
copy /y "%B%\ZZ_EWStLucia_1.wd" "WDFiles\Mods\" || goto feil
echo Ferdig: sl2 er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
