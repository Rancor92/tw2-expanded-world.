# Exe-kjeden (utviklerverktøy)

Slik lages `data/exe_patch.bin`:

1. `patch_recoil.py` og `patch_flintlock.py`: TwoWorlds2_DX10.exe → TwoWorlds2_RCMusket.exe (1bd07dee…)
2. `make_aim7.py` / `make_aim10.py`: musket- og flintlåssikting (AIM10, a7532ab6…). `make_aim7.py` lager også HERO.act-endringen som nå ligger i `twx/recipes/hero_sm.py`.
3. `make_rf14.py`: Powder Keg, skill-skudd, siktekors (RF14, 7d710961…)
4. `make_release.py`: fjerner filloggen og testkoblingen til øya (release, 40b1e162…)
5. `../make_exe_patch.py <original> <release> data/exe_patch.bin`

`make_skills.py` lagde den første skills-pakken. Oppskriftene for den ligger nå i `twx/recipes/small.py`.
Skriptene bruker absolutte stier fra arbeidsområdet (`/home/claude/...`). Hvert trinn sjekker hashen på inngangsfila.
