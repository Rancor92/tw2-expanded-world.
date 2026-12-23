# Fase 2a – uttrekksskript for RC-skonnerten (til gjennomgang, ikke kjørt)

| Fil | Hva |
|---|---|
| `manifest_2a.tsv` | Nøyaktig hva som hentes. 67 RC-oppføringer (offset, lagret og utpakket størrelse) og de forventede kildefilene. TW2-båtmappa hentes ved navn |
| `make_manifest_2a.py` | Lager manifestet fra RC-innholdsfortegnelsen, `Main.par` og `Ship_11_2.cfg`, og sjekker det mot config-referansene |
| `hent_skonnert_2a.ps1` | Uttrekket (Windows PowerShell). Leser bare, og skriver bare til en ny mappe |
| `hent_skonnert_2a.bat` | Starter `.ps1`-fila |
| `test_2a.py`, `test_2a_result.txt` | Test med stand-in-arkiver (ingen spillfiler): 12/12 |

## Hva skriptet gjør
1. **Kontrollerer først, uten å skrive noe:**
   - TW2-mappa finnes.
   - RC-mappa finnes (`..\Vendetta - curse of Raven's Cry`).
   - RC `graphics.wd` har størrelse 5 555 124 224 og innholdsfortegnelse med SHA-256 `782047a9…3606344`.
   - Alle seks TW2-arkivene finnes og har riktig størrelse.
   - Alle oppføringer ligger innenfor arkivet.
   - Staging-mappa `RCMusket_staging\skonnert_2a` finnes **ikke**. Stopper ellers.
2. **Lager så staging-mappa og skriver bare der.** Hver fil lages med `CreateNew`, så ingenting kan overskrives. Det kopierer:
   - `rc\…\*.raw`: de lagrede bytene for de 67 oppføringene, uendret. De dekodes i analysen etterpå.
   - `toc\*.toc.bin`: innholdsfortegnelsene til RC `graphics.wd` og de seks TW2-arkivene.
   - `tw2\<arkiv>\Models\EQ\BOAT_01\*.raw`: alle `.chv/.chm/.mtr/.vdf` i båtmappa, fra hvert arkiv der de finnes. Teksturer er **ikke** med.
3. `resultat_2a.tsv` (SHA-256 for hver fil, kilde, offset, størrelser) og `logg_2a.txt`.

Teksturer hentes i en egen runde, når referansene i vdf/mtr er analysert.

## Det Rancor gjør én gang (bare når kjøring er godkjent)
1. Jeg legger `hent_skonnert_2a.bat`, `hent_skonnert_2a.ps1` og `manifest_2a.tsv` i `Two Worlds II`-mappa. Det gjøres først når du sier fra.
2. Lukk spillet, dobbeltklikk `hent_skonnert_2a.bat` og vent til det står «Ferdig» (noen sekunder). Trykk en tast.
3. Si fra. Jeg leser `RCMusket_staging\skonnert_2a` (≈ 8 MB RC-data + båtfilene + innholdsfortegnelsene) og kontrollerer hashene.

Hvis skriptet skriver `STOPP: …`, er ingenting kopiert eller endret. Send meldingen til meg.
Etterpå legger jeg et slette-script for staging-mappa og de tre filene.
