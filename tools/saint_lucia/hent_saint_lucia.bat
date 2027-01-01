@echo off
rem Henter modeller, teksturer og partikler til Saint Lucia fra Ravens Cry til RCMusket_staging\saint_lucia. Leser bare; endrer ingen spillfiler.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0hent_saint_lucia.ps1"
pause
