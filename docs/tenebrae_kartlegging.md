# Call of the Tenebrae (DLC2) – kartlegging for én verden (31.12.2026)

Kilder (tools/tenebrae/kilder, hentet direkte fra WDFiles\DLC2_PC_Update1.wd og DLC2_PC_LAN.wd, som er nyeste utgave):
CAMPAIGN_CONFIG_3.txt, CAMPAIGN_CONFIG_3-HERO.txt, TWII_DLC_SP2.qtx/.dat/.lan, GAME_DATA_DLC_SP2.lan, TwoWorlds_DLC2.par.
Kollisjonssjekk: tools/tenebrae/kollisjon.py.

## Kampanjeoppsett
- Én kartgruppe: `Map = 0 20 2 2` (rutenett 6x7). Interiørene er undernivåer i gruppe 20 (20_A01_1, 20_B02_2 ...), ikke egne lag.
- Gruppe 20 er ledig i vår verden (vi tok ikke med flerspillerkartene 13-24).
- `StartLevel = 20_B02`, `CampaignChapter = 7 -1`, `ParametersContentFlag = 0x11` (grunnspill + DLC2). Sammen med PotFF (0x3) blir det 0x13.
- Egen himmel/hav (horizontDLC2.hor, Map_SeaDLC2.lnd), mye vær (209 ClipRainArea, WeatherTypeWind, FixedLevelDayTime), 38 MapScriptAttrib, 17 DisableUseDynamicTeleports. Kan legges til i vår config.
- Helten: kampanjen er laget for importert helt (oppgraderes til nivå 60) eller ferdighelter HERO_*_DLC2.

## Kampanjeskriptet (globalscript) er IKKE et hinder
`Scripts\Campaigns\Missions\DLC_2.eco` og `DLC_PIRATES.eco` er like byte for byte bortsett fra navnet (1447 byte etter navnet, 0 forskjeller).
All questlogikk ligger i de felles skriptene (TwoWorldsQuests.eco osv.), som ikke nevner DLC-ene. Én globalscript holder.

## ID-kollisjoner (hovedhinderet)
DLC2 nummererer sine quester fra Q_1, så de kolliderer med hovedspillet:
- Quester: 948 av 1124 kolliderer med hovedspillet, 65 med PotFF.
- NPC-er: 17 med hovedspillet (NPC_4..17, 45, 4104, 5001..5010), 10 med PotFF (6000-6010, 7028). Ulike personer med samme nummer.
- Tekst (.lan): 1022 felles nøkler, 948 med ulik tekst (questnavn Q_#, NPC-navn Name_#, brevmakroer <letter_*>).
- Dialoger: 287 i TWII_DLC_SP2.dat.
Løsning: gi alle DLC2-quester og de 27 NPC-ene nye nummer (fast tillegg) i .qtx, .dat og .lan.

## Dialogfila (.dat) er kartlagt – tools/potff/dlgfmt.py
- Format og byggesjekk står i dlgfmt.py. Leses og bygges tilbake byte for byte likt for hovedspillet, PotFF og DLC2.
- Hvor nummer står i .dat: dialognavnet (DQ_<quest> for alle 216 DQ-dialoger, D_<n> for 61), linjenøklene (D_<n>_<i>, DQ_<quest>_<x>.<type>_<i>, samme nøkler i .lan) og taleren per linje (u32 NPC-id; 1 = helten). Lydnavnene (CUE_<nr>_<nr>) er filnavn og skal ikke endres.
- PotFF og DLC2 har en gestetabell til slutt som viser til dialogene med INDEKS (plass i fila). Hovedspillet har ingen.
- Feil funnet i potff2: tabellen ble ikke flyttet, så 2534 PotFF-gester pekte på hovedspillets dialoger (1030 til linjer som ikke finnes). Rettet i potff3.

## Åpent
- NPC-linja: `NPC NPC_10 10 0 416 20_A1_1 10 19 ...` – felt 4 (her 416) er trolig enhetsnummeret i nivåfila, felt 2/6 quest-ID. Hvis nivåfila bare peker på felt 4, kan NPC-ene få nytt nummer uten å røre .lnd. Må bekreftes (20_B02.lnd inneholder tallene 7002/5011 o.l. 1-3 ganger).
- Om nivåfilene i gruppe 20 viser til questnummer.
- Om TwoWorldsQuests.eco har faste questnummer.
- DLC2_PC_Update1.wd har også nye utgaver av PotFF-kartene (Map_7_*, 8-12) – de gjelder allerede i spillet.
