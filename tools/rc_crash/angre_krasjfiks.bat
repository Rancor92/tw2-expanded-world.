@echo off
rem Angrer krasjfiksen for Raven's Cry: legger tilbake original VCR_Steam.exe fra RC_backup. Sletter ingenting; den fiksede flyttes til RC_backup\fiks.
cd /d "%~dp0"
if not exist "RC_backup\VCR_Steam_original.exe" goto feil
if not exist "RC_backup\fiks" mkdir "RC_backup\fiks"
move /y "VCR_Steam.exe" "RC_backup\fiks\" || goto feil
copy /y "RC_backup\VCR_Steam_original.exe" "VCR_Steam.exe" || goto feil
echo Ferdig: original VCR_Steam.exe er tilbake.
pause
exit /b 0
:feil
echo Noe gikk galt. Er spillet lukket? Ingenting er slettet.
pause
