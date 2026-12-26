@echo off
rem Tar ut musketpiraten. Sletter ingenting, fila flyttes til RCMusket_backup\Pirat1
cd /d "%~dp0"
if not exist "RCMusket_backup\Pirat1" mkdir "RCMusket_backup\Pirat1"
move /y "WDFiles\Mods\ZZ_RCPirat_1.wd" "RCMusket_backup\Pirat1\" || echo Noe gikk galt. Er spillet lukket?
pause
