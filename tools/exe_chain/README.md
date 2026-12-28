# Exe-kjeden (utviklerverktøy)

Slik lages `data/exe_patch.bin`:

1. `patch_recoil.py` og `patch_flintlock.py`: TwoWorlds2_DX10.exe → TwoWorlds2_RCMusket.exe (1bd07dee…)
2. `make_aim7.py` / `make_aim10.py`: musket- og flintlåssikting (AIM10, a7532ab6…). `make_aim7.py` lager også HERO.act-endringen som nå ligger i `twx/recipes/hero_sm.py`.
3. `make_rf14.py`: Powder Keg, skill-skudd, siktekors (RF14, 7d710961…)
4. `make_release.py`: fjerner filloggen og testkoblingen til øya (release, 40b1e162…)
5. `../make_exe_patch.py <original> <release> data/exe_patch.bin`

Fra 28.12 (installer, steg 1): `data/exe_patch.bin` lages fra skip-kjeden i stedet:

6. `make_fiende17.py` (kilde `fiende.c`) gir runde 29f (eb152734…; skip, fiender, handler, kanonkuler, mannskap, 278/278 tester).
7. `make_release2.py`: samme to fjerninger som `make_release.py` (fillogg og øya-testen). Resultat d52df5ae….
8. `../make_exe_patch.py <TwoWorlds2_DX10.exe> <release2> data/exe_patch.bin` (182 biter, 54 150 byte).

Exe-en trenger ved kjøring `RCMusket\skip.ini` (installeren skriver den fra `data/static/skip.ini`), `RCMusket\skiplyd.bin` (RC-lyder; kommer i et senere installer-steg) og `dry.wav`/`ready.wav` (finnes). Pakkene ZZ_RCSkonnert_1–6, ZZ_RCPirat_1 og ZZ_RCVendor_1 kommer i senere steg.

`make_skills.py` lagde den første skills-pakken. Oppskriftene for den ligger nå i `twx/recipes/small.py`.
Skriptene bruker absolutte stier fra arbeidsområdet (`/home/claude/...`). Hvert trinn sjekker hashen på inngangsfila.
