@echo off
rem Henter resten av teksturene til mannskapet fra Ravens Cry. Leser bare; endrer ingen spillfiler.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0hent_mannskap2_rc.ps1"
pause
