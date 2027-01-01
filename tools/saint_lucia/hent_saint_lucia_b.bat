@echo off
rem Samme uttrekk som hent_saint_lucia, men i deler paa 120 MB, til RCMusket_staging\saint_lucia_b. Leser bare; endrer ingen spillfiler.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0hent_saint_lucia_b.ps1"
pause
