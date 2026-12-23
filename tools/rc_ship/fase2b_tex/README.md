# Fase 2b – teksturuttrekk for skonnert-kandidaten (ikke kjørt)

Henter **bare** de 37 RC-teksturene som kandidaten (`../fase2a/kandidat_skonnert_2a.tsv`) refererer til. Teksturene ligger i `Vendetta - curse of Raven's Cry\wdfiles\graphics.wd`.

TW2-teksturen `Eq_boat_sail_bump.dds` (seilenes plass 1) gjenbrukes ved navn fra TW2 `Graphics.wd` og hentes **ikke** ut. RCs `SHIP_SAIL_DEST.dds` er ikke lenger referert og hentes ikke.

| Fil | Hva |
|---|---|
| `tex_scope_2b.py` → `tex_scope_2b.tsv`, `tex_scope_2b_result.txt` | Avgrensning: alle 38 teksturnavn i kandidaten, kilde og arkivmetadata (RC graphics.wd, RC update0.wd og alle 6 TW2-arkiver). |
| `make_manifest_tex_2b.py` → `manifest_tex_2b.tsv` | Manifestet (ASCII): RC-arkivets størrelse, TOC-hash og 37 oppføringer. |
| `hent_teksturer_2b.ps1` | Uttrekket (UTF-8 med BOM). Avledet fra det gjennomgåtte 2a-skriptet. TW2-delen er fjernet. |
| `hent_teksturer_2b.bat` | Starter `.ps1` med Windows PowerShell 5.1. |
| `test_tex_2b.py` → `test_tex_2b_result.txt` | Test med stand-in-arkiv: 11/11 består. |
| `pssa_2b_result.txt` | PS 5.1-kompatibilitet (0 funn) og manifestet kontrollert mot ekte RC-arkivmetadata. |

**Skriptet:**
- **Leser bare.** Det skriver bare i den **nye** mappa `RCMusket_staging\skonnert_2b_teksturer` og nekter å starte hvis den finnes. 2a-mappa røres ikke.
- **Det stopper før noe skrives** hvis RC-arkivets størrelse, TOC-ens SHA-256 (782047a9…) eller antallet (37) ikke stemmer, hvis en rad ikke er `Textures\*.dds`, hvis en oppføring ligger utenfor arkivet, eller hvis det er under 2 × 48,9 MB ledig.
- **Det skriver med `CreateNew`** og overskriver dermed aldri noe. Bytene kopieres uendret (pakket, `.raw`). `resultat_2b.tsv` har SHA-256 for hver fil.

**Én gang, bare når kjøring er godkjent:**
1. Legg `hent_teksturer_2b.bat`, `hent_teksturer_2b.ps1` og `manifest_tex_2b.tsv` i Two Worlds II-mappa.
2. Dobbeltklikk `.bat`-fila og send skjermbilde av siste vindu.
3. Står det STOPP, skal den ikke kjøres igjen. Send teksten.

**Kan ikke verifiseres her:** selve kjøringen i ekte 5.1 og ExecutionPolicy/antivirus. Det samme gjaldt 2a, som gikk uten problemer.
