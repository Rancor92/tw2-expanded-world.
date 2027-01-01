@echo off
rem Angrer sl2 (diagnose: gruppe 13 + arkivflagg 3): legger sl1-utgaven av ZZ_EWWorld_1.wd og ZZ_EWStLucia_1.wd tilbake.
rem Sletter ingenting; sl2-filene flyttes til RCMusket_backup\sl2_angret.
cd /d "%~dp0..\.."
set B=RCMusket_backup\sl2_inst
set M=RCMusket_backup\sl2_angret
if not exist "%B%\ZZ_EWWorld_1.wd" goto feil
if not exist "%B%\ZZ_EWStLucia_1.wd" goto feil
if not exist "%M%" mkdir "%M%"
move /y "WDFiles\Mods\ZZ_EWWorld_1.wd" "%M%\" || goto feil
move /y "WDFiles\Mods\ZZ_EWStLucia_1.wd" "%M%\" || goto feil
copy /y "%B%\ZZ_EWWorld_1.wd" "WDFiles\Mods\" || goto feil
copy /y "%B%\ZZ_EWStLucia_1.wd" "WDFiles\Mods\" || goto feil
echo Ferdig: sl1 er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
