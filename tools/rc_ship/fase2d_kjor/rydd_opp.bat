@echo off
rem Opprydding 24.12.2026: flytter alle test-exe-er, testpakker for skonnerten, logger og hjelpeskript til
rem RCMusket_backup\opprydding_2026-12-24 (samme mappestruktur). Sletter ingenting. Angres med angre_opprydding.bat.
rem Etterpaa er skonnerten RC_SKONNERT_01 (ZZ_RCSkonnert_1/2/3.wd) og exe-en TwoWorlds2_RCMusket_Skonnert.exe.
cd /d "%~dp0"
if not exist "WDFiles\Mods\ZZ_RCSkonnert_1.wd" (echo STOPP: WDFiles\Mods\ZZ_RCSkonnert_1.wd mangler, ingenting er flyttet & pause & exit /b)
if not exist "TwoWorlds2_RCMusket_Skonnert.exe" (echo STOPP: TwoWorlds2_RCMusket_Skonnert.exe mangler, ingenting er flyttet & pause & exit /b)
for %%D in ("RCMusket_backup\opprydding_2026-12-24" "RCMusket_backup\opprydding_2026-12-24\WDFiles\Mods" "RCMusket_backup\opprydding_2026-12-24\RCMusket") do if not exist %%D mkdir %%D
call :flytt "dekk_logg.txt" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "helt_logg.bin" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "skip_dump.bin" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "hent_skonnert_2a.bat" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "hent_skonnert_2a.ps1" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "hent_teksturer_2b.bat" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "hent_teksturer_2b.ps1" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "manifest_2a.tsv" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "manifest_tex_2b.tsv" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "fjern_dekk_exe.bat" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "fjern_dekk_logg_exe.bat" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "fjern_dekk2_exe.bat" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "fjern_kant_exe.bat" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "fjern_kant2_exe.bat" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "fjern_park246_exe.bat" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "fjern_skip_exe.bat" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "fjern_skip2_exe.bat" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "fjern_test9_skonnert.bat" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "fjern_test9z_kjorbar.bat" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "fjern_test9zq_vant.bat" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "fjern_test9zr_kanon.bat" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "fjern_test9zt_enkel.bat" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "fjern_test9zv_skall.bat" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "fjern_test9zw_dekk2.bat" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "fjern_test9zx_dekk.bat" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "fjern_test9zy_varianter.bat" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "TwoWorlds2_RCMusket_RF14_exit40_dekk_logg.exe" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "TwoWorlds2_RCMusket_RF14_exit40_dekk.exe" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "TwoWorlds2_RCMusket_RF14_exit40_dekk2.exe" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "TwoWorlds2_RCMusket_RF14_exit40_dump.exe" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "TwoWorlds2_RCMusket_RF14_exit40_dump2.exe" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "TwoWorlds2_RCMusket_RF14_exit40_kant.exe" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "TwoWorlds2_RCMusket_RF14_exit40_kant2.exe" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "TwoWorlds2_RCMusket_RF14_exit40_park.exe" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "TwoWorlds2_RCMusket_RF14_exit40_park246.exe" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "TwoWorlds2_RCMusket_RF14_exit40.exe" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "TwoWorlds2_RCMusket_RF14_skip.exe" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "TwoWorlds2_RCMusket_RF14_skip2.exe" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "TwoWorlds2_RCMusket_RF14.exe" "RCMusket_backup\opprydding_2026-12-24"
call :flytt "WDFiles\Mods\ZZ_RCIsland_test9_skonnert_1.wd" "RCMusket_backup\opprydding_2026-12-24\WDFiles\Mods"
call :flytt "WDFiles\Mods\ZZ_RCIsland_test9_skonnert_2.wd" "RCMusket_backup\opprydding_2026-12-24\WDFiles\Mods"
call :flytt "WDFiles\Mods\ZZ_RCIsland_test9_skonnert_3.wd" "RCMusket_backup\opprydding_2026-12-24\WDFiles\Mods"
call :flytt "WDFiles\Mods\ZZ_RCIsland_test9z_kjorbar_1.wd" "RCMusket_backup\opprydding_2026-12-24\WDFiles\Mods"
call :flytt "WDFiles\Mods\ZZ_RCIsland_test9z_kjorbar_2.wd" "RCMusket_backup\opprydding_2026-12-24\WDFiles\Mods"
call :flytt "WDFiles\Mods\ZZ_RCIsland_test9z_kjorbar_3.wd" "RCMusket_backup\opprydding_2026-12-24\WDFiles\Mods"
call :flytt "WDFiles\Mods\ZZ_RCIsland_test9zq_vant.wd" "RCMusket_backup\opprydding_2026-12-24\WDFiles\Mods"
call :flytt "WDFiles\Mods\ZZ_RCIsland_test9zr_kanon.wd" "RCMusket_backup\opprydding_2026-12-24\WDFiles\Mods"
call :flytt "WDFiles\Mods\ZZ_RCIsland_test9zt_enkel.wd" "RCMusket_backup\opprydding_2026-12-24\WDFiles\Mods"
call :flytt "WDFiles\Mods\ZZ_RCIsland_test9zv_skall.wd" "RCMusket_backup\opprydding_2026-12-24\WDFiles\Mods"
call :flytt "WDFiles\Mods\ZZ_RCIsland_test9zw_dekk2.wd" "RCMusket_backup\opprydding_2026-12-24\WDFiles\Mods"
call :flytt "WDFiles\Mods\ZZ_RCIsland_test9zx_dekk.wd" "RCMusket_backup\opprydding_2026-12-24\WDFiles\Mods"
call :flytt "WDFiles\Mods\ZZ_RCIsland_test9zy_varianter.wd" "RCMusket_backup\opprydding_2026-12-24\WDFiles\Mods"
call :flytt "RCMusket\skip_fart.bin" "RCMusket_backup\opprydding_2026-12-24\RCMusket"
echo.
echo Ferdig. Start spillet med TwoWorlds2_RCMusket_Skonnert.exe og skriv: Create RC_SKONNERT_01
pause
exit /b
:flytt
if not exist "%~1" (echo finnes ikke: %~1 & exit /b)
if exist "%~2\%~nx1" (echo STOPP: finnes allerede i backup, ikke flyttet: %~1 & exit /b)
move "%~1" "%~2\" >nul && echo flyttet: %~1
exit /b
