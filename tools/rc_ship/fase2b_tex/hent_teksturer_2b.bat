@echo off
rem Fase 2b: henter ut de 37 RC-teksturene skonnert-kandidaten bruker til RCMusket_staging\skonnert_2b_teksturer.
rem Endrer ingen spillfiler. Stopper hvis staging-mappa finnes fra foer.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0hent_teksturer_2b.ps1"
pause
