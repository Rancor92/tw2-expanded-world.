@echo off
rem Henter lyder, brann og skadde skrogdeler fra Ravens Cry. Leser bare; endrer ingen spillfiler.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0hent_skip_rc.ps1"
pause
