@echo off
rem Henter RCs papegoye- og krabbelyder til RCMusket_staging\dyrelyd. Leser bare; endrer ingen spillfiler.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0hent_dyrelyd.ps1"
pause
