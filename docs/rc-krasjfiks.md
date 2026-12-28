# Raven's Cry: krasjfiks (28.12.2026)

Rancor: «spiller crasher ofte … ikke noe vi har gjort». Tre krasjdumper i spillmappa (`vcr_steam_65537_crash_*.mdmp`, 23.12 og to fra 27.12).

## Funn
- BEVIST: alle tre krasjer i `VCR_Steam.exe+0x81064` (c0000005, lesing av adresse 0), i opplastingen av teksturer (`APIDX10\D3DTexture.cpp`).
  - `[esi+0x48]` (ID3D10-teksturen) er null. Spillet kaller likevel `vt+0x28` (Map) og `vt+0x2c` (Unmap) på den.
- BEVIST: `VCR_Steam.exe` mangler Large Address Aware (Characteristics 0x102), så spillet får bare 2 GB adresserom. Exe-en er byte-lik `rc/game.exe` (sha256 c1384da8…).
- ANTATT: teksturen mangler fordi spillet går tom for minne innenfor de 2 GB. Det passer med at krasjet kommer etter en stund.

## Fiks (`tools/rc_crash/make_vcr_fix.py`, test `test_vcr_fix.py` 2/2 PASS)
1. Large Address Aware slått på, så spillet får 4 GB på 64-bit Windows.
2. Vakt ved `0x48105b`: jmp til hule `0x435671` (int3-utfylling). Er teksturen 0, settes `[esi+0xa4] = -1` og funksjonen avsluttes som normalt. Ellers fortsetter den som før.
- Installert som `VCR_Steam.exe` (sha256 38a8b07e…). Originalen ligger i `RC_backup\VCR_Steam_original.exe`.
- Angres med `angre_krasjfiks.bat` i RC-mappa. Den flytter den fiksede exe-en til `RC_backup\fiks`.
- Steam kan legge tilbake originalen ved «verify files» eller oppdatering.
