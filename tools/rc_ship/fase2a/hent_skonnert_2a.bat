@echo off
rem Fase 2a: henter ut RC-skonnerten (riggnivaa 1) og TW2-baatens modell til RCMusket_staging\skonnert_2a.
rem Endrer ingen spillfiler. Stopper hvis staging-mappa finnes fra foer.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0hent_skonnert_2a.ps1"
pause
