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

## Windows PowerShell 5.1 – statisk gjennomgang (23.12)
Kjøringen er bare prøvd i PowerShell 7.4. `.bat`-en starter `powershell.exe`, som er Windows PowerShell 5.1, så skriptet er gått gjennom for 5.1:

**Sjekket her:**
- PSScriptAnalyzer 1.23 med 5.1-profilen (Win10 1809, PS 5.1, .NET Framework 4.x) for syntaks, kommandoer og .NET-typer: **0 funn**. Det som er igjen er bare stilvarsler (Write-Host, posisjonsparametre).
- `.ps1` er UTF-8 **med BOM**. Uten BOM leser 5.1 fila som ANSI, og «ø/å» i meldingene blir feil. `.bat` og manifest er rene ASCII.
- **Navn som bare skilte seg på store/små bokstaver:** PowerShell ser ikke forskjell, så `$L/$l`, `$p` (brukt til tre ting), `$n/$N` og `$h` har fått egne navn (`$descLen`, `$sizePos`, `$dirPos`, `$arcPath`, `$arcLen`, `$rcLen`, `$copied`, `$chunk` osv.). Den samme feilen (`$sha`/`$Sha`) knakk første versjon.
- **`$PSScriptRoot` brukes ikke lenger i param-standardverdier.** Mappa finnes nå i skriptkroppen via `$MyInvocation.MyCommand.Path`.
- **Stiene sammenlignes med `OrdinalIgnoreCase`**, slik at E:\ og e:\ ikke stopper kjøringen.
- **`trap` på toppnivå:** en uventet .NET-feil gir én STOPP-linje og exit-kode 1. Linja sier også om staging-mappa rakk å bli laget.
- **Bytepresisjon:**
  - Lesing skjer i løkke til nøyaktig n byte (kort lesing = STOPP).
  - Offset er `long`, og lagret størrelse sjekkes (0 < størrelse ≤ 256 MB) før `int`.
  - zlib-hodet (0x78) sjekkes før de 2 bytene hoppes over.
  - Hele innholdsfortegnelsen må være lest før oppføringene brukes.
  - Hver oppføring må ligge innenfor arkivet.
  - Filer skrives med `CreateNew` (overskriver aldri).
- **Ekte arkiver:** skriptets egen TOC-leser er kjørt på fem ekte arkiver fra disken din (TW2 v3: Physx, Levels, Startup; RC v4: update0, physic). Den ga samme oppføringer som Python-leseren som laget manifestet (`test_toc_real_result.txt`).
  - RC v4 har 159 ekstra byte etter listen i update0.wd. Det er normalt, og skriptet godtar det nå.
- Stand-in-testen er kjørt på nytt: **12/12 PASS**.
- Lengste utfil-sti er 138 tegn (grensen er 260).

**Kan ikke verifiseres uten PC-en:**
1. Selve kjøringen i ekte 5.1. Analysen er statisk, og det finnes ingen 5.1-motor her.
2. Om ExecutionPolicy/GPO eller antivirus stopper `-ExecutionPolicy Bypass`.
3. Hvordan konsollen viser «ø/å» (gjelder bare meldingene; loggfilene er UTF-8).
4. TOC-en til selve TW2 Graphics.wd og Update11–20, og RC graphics.wd lest av PowerShell. RC-TOC-ens hash er sjekket mot hodet du hentet før. Hele TW2 Graphics.wd er ikke lastet hit.
5. Om båtfilene faktisk ligger i Graphics.wd/Update20.wd slik manifestet antar. Mangler de, stopper skriptet med navn på fila som mangler.
6. Ledig plass på E: (trenger ca. 8 MB).

## Det Rancor gjør én gang (bare når kjøring er godkjent)
1. Jeg legger `hent_skonnert_2a.bat`, `hent_skonnert_2a.ps1` og `manifest_2a.tsv` i `Two Worlds II`-mappa. Det gjøres først når du sier fra.
2. Lukk spillet, dobbeltklikk `hent_skonnert_2a.bat` og vent til det står «Ferdig» (noen sekunder). Trykk en tast.
3. Si fra. Jeg leser `RCMusket_staging\skonnert_2a` (≈ 8 MB RC-data + båtfilene + innholdsfortegnelsene) og kontrollerer hashene.

Hvis skriptet skriver `STOPP: …`, er ingenting kopiert eller endret. Send meldingen til meg.
Etterpå legger jeg et slette-script for staging-mappa og de tre filene.
