@echo off
rem Henter RCs kanoneffekter, kanonkule og partikkelteksturer til RCMusket_staging\kanon_rc (leser bare; endrer ingen spillfiler).
rem Stopper hvis staging-mappa finnes fra foer.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0hent_kanon_rc.ps1" -Manifest "%~dp0manifest_kanon.tsv" -StagingName "RCMusket_staging\kanon_rc"
pause
