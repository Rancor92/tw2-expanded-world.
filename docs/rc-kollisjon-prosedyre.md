# Kollisjon for Raven's Cry-modeller i TW2: prosedyre

Bekreftet i spillet 22.12.2026 (Rancor). Kollisjonen fungerer svært bra på RC-øya med den
offline-sjekkede pakken `ZZ_RCIsland_7_PHXFIX_test.wd`.

## 0. Oppskrift for import av hele RC-øyer (kortversjon, 23.12)

Dette er det som er bevist på Dead Man's Treasure (RC 37_B02 → TW2-sektor). Detaljer og bevis står i §1–19.
Alle skript ligger i repoet under `tools/rc_island/` (samme mappestruktur som i arbeidsområdet, se README der).

**A. Sektoren (.lnd)**
1. RC-sektor (LN v21) → TW2-sektor (LN v3) med `re/lndconv.py`. Formatet er funnet ved å kjøre spillenes egne lesere i emulator (`re/trace_tw2.py`, `re/trace_rc.py`). Seksjoner med lik leser kopieres, de andre skrives om. Markørblokken tas fra en TW2-mal (`tw_1_E07.lnd`).
2. `island/make_island.py` bygger sektoren: objekter (`--objects`), RCs 16 terrengteksturer + 8 grasteksturer (`--rc-textures`), gress (`--grass`). Teksturlista = RCs 24 + TW2s væsker + de første 16 RC-gressmodellene + 16 fisk.
3. Havflaten er **24.0625** (ikke 7.5). `SEA_Z = 7.5` i `lndconv.py` er fortsatt feil for løse vrakdeler, `PHX_Z` brukes for props.
4. Testing: exe-en leder en eksisterende PotFF-sektor til den nye (`Levels\Map_7_D03.lnd` → `Levels\MOD\Map_RC_37_B02.lnd` via REDIR-tabellen). Release-exe-en har IKKE denne koblingen. En ekte løsning for nye sektorer (egen plass på kartet) er ikke laget ennå.

**B. Modeller og teksturer**
1. `island/assets.py` finner hvilke RC-filer øya trenger (modeller med områdeangivelser utvidet, teksturene deres, terreng- og grasteksturer).
2. `fix_shaders` bytter RC-skyggeleggere som TW2 ikke har (`SHADER_MAP`), ellers tegner TW2 modellen flat og uten tekstur. Deler med gjennomsiktige skyggeleggere (`SEE_THROUGH`: blader, gress, alfa, blend) får ingen kollisjon. Gress, bakkedekor og busker (`NO_COLLISION`) og `shipwreck_02_1` (`NO_COLLISION_MESHES`) får ingen kollisjon.
3. `island/pack_island.py` pakker alt i wd-er under 23 MB hver (grensen for overføring til PC-en). Full bygging med galeonen tar ~6 min.

**C. Kollisjon – reglene som MÅ holde (ellers må alt testes på nytt i spillet)**
1. RCs egen kollisjon (PhysX 3, MESH v12) kan ikke brukes. Vi koker den **synlige LOD-0-modellen** på nytt med TW2s egen `PhysXCooking.dll` (2.8.3) i emulator (`physx/py/nxcook.py`). DLL-en kommer fra TW2s PhysX-installer og skal ikke i repoet.
2. Kokte punkter i **verdensakser**: punkt = (Vertexes · SelfMatrix · ParentMatrix⁻¹), så (x,y,z) → (−x, z, y). Radvektorer, matrisen først.
3. `NumFaces` = antall **indekser** (3 × trekanter). Maks 20 000 punkter per bit (16-bit indekser).
4. Verditypene: Faces/Vertexes/VISBoxData 23, PAffected 17, SelfMatrix/ParentMatrix 21, Type/SelfID/NumFaces/NumVertexes 18, Name 22. Feil type krasjer spillet.
5. **Skala:** TW2 skalerer ikke mesh-kollisjon. Hver skala modellen står i trenger sin egen fil `<mesh>@S.SS.phx` (skala × 100 avrundet, f.eks. `@0.60`). Gjelder også TW2-modeller med skala ≠ 1 (`scaled_tw2_phx`). Lag aldri filer med samme navn som TW2s egne.
6. Oppslagsrekkefølge i spillet: `<mesh>.phs` → `<mesh>@S.SS.phx` (bare hvis skala ≠ 1) → `<mesh>.phx` → reserve.
7. Sjekk alt offline før spilltest (`ab/verify_candidate.py`): kokte punkter = (−x,z,y) av egne Vertexes, = synlige punkter × skala, identitetsmatriser, NumFaces = indekser, `@`-kopier har utstrekning nøyaktig s. Referanse: `diag/verify_ref.py` skal gjenskape TW2s `2_STONE_09_4` eksakt.
8. Bevis i spillet med filloggen (test-exe med FILELOG): `X.phs` → `X@0.60.phx` uten `X.phx` etterpå = riktig. `X.phx` rett etter = skalert fil mangler.
9. Lasterekkefølge i `Mods`: samme fil i to wd-er → den som sorterer sist (eller er nyest) vinner (bevist i spillet, ikke i koden).

**D. Dyr og fysikk-props**
1. Krabber virker (egen `ZZ_RCCrab.par`, `CRAB.act`/`CRAB2.act`, modeller og teksturer; `ab/crab/make_crab.py`).
2. Flytende props (kasser/tønner) lastes, men sover/er frosset og usynlige på avstand til de berøres. Årsak sporet til TW2s strømming (radius 800, ruter på 160) og `CPassive`-frysing (`0x7096a0`). Ikke løst. Bruk bare kasser, senter på vannlinja (`PHX_Z`).

**E. Fortsatt åpent før hele øyer**
- Kollisjonsfiksen og øya-byggingen er ikke i installer-oppskriftene ennå. Kokeren må da kjøre på brukerens PC.
- `pack_island.py` er ikke verifisert med full ombygging mot de 34 godkjente kollisjonshashene.
- Egen kartplass for nye sektorer (i stedet for å overta 7_D03).

## 1. Baseline (den fungerende versjonen)

| Hva | Sti | SHA-256 |
|---|---|---|
| Testpakken, 34 .phx, 8 108 032 byte | `/home/claude/ab/ZZ_RCIsland_7_PHXFIX_test.wd`. På PC-en: `E:\SteamLibrary\steamapps\common\Two Worlds II\WDFiles\Mods\ZZ_RCIsland_7_PHXFIX_test.wd` | `3b4b41f32477218f2b495e335af3229e247929b904e1406688a7c8977248cd48` |
| Løse kandidatfiler og manifest | `/home/claude/ab/phx_candidate/` og `MANIFEST.txt` (SHA-256, størrelse og sti per fil) | står i manifestet |
| Kontrollrapport, 34 OK og 0 feil | `/home/claude/ab/verify_report.txt` | – |
| Originalarkivene (urørt) | `/tmp/isl/ZZ_RCIsland_5.wd`, `_6.wd`. Like på PC-en: 22 102 016 og 6 764 544 byte | `60585449…` og `2e5a17be…`, bare de første 16 tegnene er notert |
| Eksportøren før fiksen | `/home/claude/ab/assets_before_axisfix.py` | – |

## 2. Slik bygger TW2 et kollisjonsobjekt (sporet i TwoWorlds2-exe)

1. `0x5c8be0` er konstruktøren for fysikkobjektet. Den kaller `0x5c3d20`, som leser skalaen fra
   objektet (+0x7c/+0x80/+0x84) og modellnavnet.
2. `0x5c3a00` slår opp kollisjonsfila i denne rekkefølgen:
   1. Modeller med navn som starter på `TREE::`/`HLGH::` hoppes over.
   2. `<mesh>.phs`
   3. Hvis |skala.x − 1| > 1e-4: `<mesh>@%d.%02d.phx`. Skala × 100 rundes som i `0x424500`,
      så 0.6 gir `@0.60` og 1.51 gir `@1.51`.
   4. `<mesh>.phx`
   5. En reservemodell.

   Prefikset er `Models\`, og banen er modellnavnet fra objektposten uten `.vdf`.
3. `0x5c7b40`: brukes en `@`-fil, settes skalaen til (1,1,1). Det er bekreftet at den tvinges til 1;
   at flagg 0x40 betyr «ferdigskalert», er min tolkning. Verdensmatrisen kommer fra `0x7a9450`.
4. `0x9ff610` → `0xa13c60` → `0xa13bc0` → `0xa124c0` og `0xa10850` lager formbeskrivelsene:
   - lokal posisjon = node.pos × skala
   - masse × sx·sy·sz
   - skin width fra noden, ellers −1 (SDK-standard)
   - bokser: halvmål × |skala|
5. `0x9f97b0` lager **mesh-noder fra de ferdigkokte dataene, uten skala**. Derfor må hver skala
   ha sin egen `@S.SS`-fil når modellen er en mesh.
6. Ingen parameter for sektor eller verden går inn i formen. Karakterkontrolleren bruker globale
   verdier: `physX.char.SkinWidth` = 1.0 og `StepOffset` = 1.2.
7. TW2s egne sektorer skalerer aldri slike kollisjonsobjekter. A01 har 0 av 2 993, E07 har 0 av 1 681.

## 3. PHX-format: reglene som må følges

- **Transformrekkefølge:**
  - Formel: kokt punkt = (Vertexes · SelfMatrix · ParentMatrix⁻¹) avbildet med (x,y,z) → (−x, z, y).
  - Punktene er radvektorer, og matrisen brukes **først**, så aksene.
  - Sjekket mot alle 1 450 mesh-noder i TW2s `x/all_Physx` med `/home/claude/diag/order.py`:
    1 332 er eksakte, og 118 er sammenslåtte punkter med avvik under 1e-6. 1 192 av nodene har
    egen matrise, så en enkel global akseombytting er feil.
- **`Vertexes`** lagres i tegne-aksene. Bare `VISBoxData` (den kokte dataen) er i verdensakser.
- **`NumFaces`** er antall **indekser**, altså 3 × antall trekanter. Det gjelder i alle 222
  TW2-noder som ble sjekket. Den gamle feilen var at vi lagret antall trekanter.
- **Verditypene til egenskapene** må være som TW2s, ellers krasjer spillet:
  - Faces, Vertexes og VISBoxData: 23
  - PAffected: 17
  - SelfMatrix og ParentMatrix: 21
  - Type, SelfID, NumFaces og NumVertexes: 18
  - Name: 22
- **Mesh-node:** `Type`=1, og den har en barnenode `0xffff0001` med `VISBoxSize` og
  `VISBoxData` (NXS\x01 MESH v1, PhysX 2.8.3).
- **Kokeren:** TW2s egen `PhysXCooking.dll` (2.8.3), kjørt i emulator via
  `/home/claude/physx/py/nxcook.py`. DLL-en ligger i `/home/claude/physx/run` og kommer fra
  TW2-installasjonens PhysX-installer. Den skal ikke ligge i repoet.
- **RC-kollisjon** (PhysX 3, MESH v12) kan ikke brukes. Vi koker den synlige LOD-0-modellen på
  nytt («kompleks kollisjon»):
  - Gjennomsiktige skyggeleggere hoppes over (`SEE_THROUGH`).
  - Gress, bakkedekor og busker får ingen kollisjon (`NO_COLLISION`).
  - Modellen deles i biter på høyst 20 000 punkter, fordi indeksene er 16-bit.

## 4. Kode

- `/home/claude/island/assets.py`:
  - `AXES` og `_mesh_node`: koker i verdensakser og lagrer NumFaces som antall indekser.
  - `_render_parts`: bruker tegnedelens egne matriser. Rekkefølgen her er *antatt*, siden ingen
    deler på øya har slike matriser.
  - `make_phx`: koker RC-modellen.
  - `scaled_tw2_phx(data, s)`: lager en `@S.SS`-kopi av TW2s egen fil. Punktene bakes gjennom
    matrisene, ganges med s og kokes på nytt.
  - `phx_name`: lager filnavnet.
- `/home/claude/ab/gen_phx_candidate.py`: kandidatfiler pluss `MANIFEST.txt`.
- `/home/claude/ab/verify_candidate.py`: lesekontroll, rapporten havner i `verify_report.txt`.
- `/home/claude/diag/verify_ref.py`: koker TW2s referansesteiner på nytt og sammenligner.
- `/home/claude/ab/pack_phxfix.py`: den isolerte test-wd-en.
- `/home/claude/ab/pack_swap.py`: variant B, erstatningskopier av `_5`/`_6` som ikke avhenger av
  lasterekkefølgen.
- `/home/claude/island/pack_island.py`: full bygging.
  - Er nå endret slik at TW2-modeller med skala ≠ 1 får `@S.SS`-kopi. Den gamle utgaven ligger i
    `/home/claude/ab/pack_island_before_phxfix.py`.
  - **Ikke verifisert:** at en full ombygging gir de samme 34 hashene. Kjøringen ble stoppet fordi
    den tok for lang tid, rundt 6 minutter med galeonen.

## 5. Prosedyre for nye RC-modeller

1. **Hent ut kilden.** Ta RC-modellen (`.vdf` og `.mtr`) med WD-utdrag-verktøyet. RCs
   `graphics.wd` er 5.5 GB og kan ikke hentes direkte. Utdragene ligger i
   `/home/claude/rcis/graphics_utdrag.wd` og `/home/claude/rcis2/graphics_utdrag.wd`.
2. **Finn skalaene.** Plukk ut skalaene modellen faktisk står i fra objektpostene. Bruk sporingen
   av spillets leser (`/home/claude/re/trace_tw2.py` og `/home/claude/diag/objdiff.py`; felt 22 er
   skala x, felt 25 er variant).
3. **Kok kollisjonen.**
   - Med skala 1: `make_phx`. Med skala ≠ 1: én fil per skala, `<mesh>@S.SS.phx`.
   - TW2-modeller med skala ≠ 1 får `scaled_tw2_phx` fra TW2s egen fil.
   - Lag aldri en fil med samme navn som TW2s egne filer.
4. **Sjekk offline** (`verify_candidate.py`). Alt dette skal holde før noe testes i spillet:
   - Kokte punkter = (−x, z, y) av egne Vertexes. Toleranse 1e-4 relativt.
   - Kokte punkter = synlige punkter × skala i verdensakser.
   - Matrisene er identitet, og NumFaces = antall indekser.
   - For `@`-kopier av TW2-filer: utstrekningen er nøyaktig s på alle akser.
   - En referansesjekk: `verify_ref.py` skal gjenskape TW2s egen `2_STONE_09_4` med samme flagg,
     punkter og trekanter.
5. **Bygg en isolert wd** som bare inneholder kollisjonsfilene (`pack_phxfix.py`). Les den
   tilbake: riktig antall oppføringer, byte-identiske filer, ingen andre filer. Noter SHA-256 og
   oppdater manifestet.
6. **Overfør:** `device_commit_files` fra `/mnt/user-data/outputs/...` til `WDFiles\Mods\`.
   - Spillet må være lukket, ellers er fila låst.
   - Hent fila tilbake med `device_stage_files` og sjekk at SHA-256 er lik.
7. **Lasterekkefølge:** når to wd-er i `Mods` har samme fil, vinner den som sorterer sist
   alfabetisk eller er nyest. Det er bevist i spillet ved at `_test3` vant over `_test`/`_test2`,
   ikke ved kodesporing. Vil du unngå usikkerheten helt, bruk variant B.

## 6. Bevis med fil-loggen

- `TwoWorlds2_RCMusket.exe` skriver hvert filoppslag til
  `E:\SteamLibrary\steamapps\common\Two Worlds II\RCMusket\filelog.txt` (`FILELOG_BS=True` i
  `/home/claude/exepatch/patch_flintlock.py`). Loggen viser stier, ikke hvilket arkiv fila kom fra.
- **Skalert fil funnet:** `X.phs` → `X@0.60.phx`, og *ingen* `X.phx` rett etter.
- **Skalert fil mangler:** `X.phs` → `X@0.60.phx` → `X.phx`. Spillet bruker da kollisjon i full
  størrelse. Eksempel fra loggen 22.12 kl. 10:38, linje 9892–9894, `1_ROCK_02_1`.
- **Sjekk at pakken er aktiv:** filer som bare finnes i testpakken, som `1_ROCK_02_*@0.60.phx`,
  skal bli slått opp uten at den vanlige fila slås opp etterpå.
- **Slik henter du loggen:** `device_stage_files` på stien over, og grep etter `@` og modellnavnet.

## 7. Feller vi gikk i

- Våre kokte punkter lå i tegne-aksene, ikke verdensaksene. Kollisjonen lå da rotert 90° og
  speilet, og føltes «for stor»/«stopper for tidlig».
- TW2-steiner i skala 0.6 uten `@0.60` fikk kollisjon i full størrelse, 1/0.6 = 1.67 ganger.
- `NumFaces` var antall trekanter i stedet for antall indekser.
- Feil verditype på egenskapene krasjet alle lagringer.
- Kokeren i emulatoren gikk tom for heap. Den nullstilles nå for hver koking.
- Feilsporene som **ikke** var årsaken:
  - Vannkartet: RC er konsistent med TW2-regelen, og havflaten er 24.0625, ikke 7.5.
  - 21-byte-tabellen.
  - Bakketyper.
  - Plasseringsfeltene.
- Fortsatt feil, men utenfor kollisjonen: `SEA_Z = 7.5` i `lndconv.py` brukes til å legge ut løse
  vrakdeler. Den skal være 24.0625.
- `Engine.ShowPhysX` tegner ingenting i denne utgaven og kan ikke brukes til feilsøking.
- En RC-boks i kollisjonsdata er en enhetskube strukket av matrisen. Det er ikke det samme som
  TW2s TMin/TMax.

## 8. Reversering

- **Fjerne fiksen:** slett `WDFiles\Mods\ZZ_RCIsland_7_PHXFIX_test.wd`. Originalene `_5`/`_6` er
  aldri endret.
- **Variant B:** legg originalene `_5`/`_6` tilbake fra backup-mappa.
- **Kode:** legg tilbake `/home/claude/ab/assets_before_axisfix.py` og
  `/home/claude/ab/pack_island_before_phxfix.py`.

## 9. Mangler og åpne punkter

- `pack_island.py` er ikke verifisert med full ombygging (se 4).
- Kollisjonsfiksen bør inn i installer-oppskriftene (`twx/recipes/`). Kokeren må da kjøre på
  brukerens PC med TW2s egen `PhysXCooking.dll`.
- Før utgivelse: slå av FILELOG, fjern D03-omdirigeringen og slett test-wd-ene (`_test`, `_test2`,
  `_test3`, `_7_PHXFIX_test`).

## 10. Kandidat: flytende props (ikke testet i spillet)

- **Kilde:** RC 37_B02 har 12 vrakdeler. Klassene er `PHX_SHIPWRECK_1`–`_5`, med 4 byte tilstand,
  og de står på z ≈ 24.1, altså på vannflaten (24.0625). Klassene finnes ikke i TW2s parametre.
- **Mapping:** de blir TW2s egne fysikk-props.
  - `_1` → `PHX_CRATE_01`
  - `_2` og `_4` → `PHX_BARREL_02`
  - `_3` og `_5` → `PHX_CRATE_03`
  - Posten får samme posisjon og rotasjon som i RC. Modellfeltet er `''`, flagget 0, varianten −1
    og tilstanden 4 byte. Felt b settes lik z, slik TW2 gjør i `Map_7_A01_1.lnd` (for eksempel
    posten på `0x31e3c`).
- **Kode:**
  - `lndconv.PHX_TO_TW2` er av som standard. Den gamle utgaven ligger i
    `/home/claude/ab/lndconv_before_props.py`.
  - Byggeskriptet er `/home/claude/ab/props/make_props_lnd.py`.
- **Kontroll:**
  - Grunnversjonen er byte-identisk med sektoren i den installerte `ZZ_RCIsland_test3.wd`
    (SHA-256 `ca4a0780…`).
  - Kandidaten leses av TW2-leseren i emulator helt til slutten av fila.
  - Objektdiffen viser bare 12 faste `MID_W`-vrakmodeller (z 7.5) byttet mot 12 `PHX_*` (z 24.1).
    Alt annet er uendret.
- **Pakke:** `/home/claude/ab/props/ZZ_RCIsland_test4_props.wd`, med bare sektorfila.
  - SHA-256: `5121ff3cca8f2c3adb567b24ebb208b34b2a66a3bc3cf8140b1f60ead9165a8d`
  - Sektorfila: `de31df58eec444f9c1c16ffe7286ca9347bd9d5828c714a99a6b2713e89b035e`
  - Den vinner over `_test3`, siden den både sorteres sist og er nyest.
  - Reversering: slett fila.
- **Usikkert:**
  - At TW2s kasser og tønner faktisk flyter, er Rancors observasjon og ikke vist i koden.
  - I TW2s egne `PHX_*`-poster peker modellfeltet på typeindeks 3 (`OLORUM_04_DLC1`), ikke på
    tom streng. Vi bruker tom streng, slik RC gjør.

## 11. Kandidat: krabber (ikke testet i spillet)

- **Kilder:**
  - Fra RCs `wdfiles\graphics.wd`, hentet med WD-utdrag og søket `CRAB_0[12]` til
    `Downloads\graphics_utdrag-crabs.zip`: `.chv` og `.chm` for `CRAB_01`/`CRAB_02` samt
    teksturene `CRAB_01.DDS`, `CRAB_02.DDS` og `CRAB_01_BUMP.DDS`.
  - `rc/x_startup/ActionSets/CRAB.act` og `CRAB2.act`.
  - `rc/x_physic/Physic/ANIMALS/CRAB_01/ANI_CRAB_01.phs`.
- **Plassering:** RC 37_B02 har 23 krabber, 5 × `CRAB_01_1` og 18 × `CRAB_02_1`. De er enheter med
  flagg 0, ingen tilstand og tomt modellfelt, og står på RCs posisjoner.
- **Klasse:** `Parameters\ZZ_RCCrab.par` er en egen mod-par. Spillet laster `Parameters\*.par`.
  - Den kloner TW2s `HEN_01` (passivt `SM_ANIMAL`, felt 3 = 0), uten lydsett.
  - Felt 2 er `.chv`, felt 45 er `.act` og felt 51 er `.phs`.
  - `CRAB_02` bruker `CRAB_01`s `.phs`.
- **Tilpasning:** i `.act`-hodet er versjonen satt til 3.0.0.0, og `capHOffset`, `hotspotsCueName` og
  `minAppVersion` er fjernet, slik at det ligner TW2s egne filer. Teksturene lagres med stavemåten
  `.chv` bruker: `Crab_01.dds` osv.
- **Kontroll:**
  - `.chv` og `.chm` har samme egenskaper og verdityper som TW2s, pluss noen ekstra.
  - `.phs` har samme hode som TW2s `ANI_RAT_01.phs`.
  - Sektoren er lik den installerte, pluss 23 krabber. TW2-leseren i emulator leser den helt til
    slutten av fila.
- **Pakke:** `/home/claude/ab/crab/ZZ_RCIsland_test5_crabs.wd`
  - SHA-256: `3cf336e92d12674cd532e256e8b465af0824e29e8323ee6c12534131fd58f763`
  - Byggeskript: `/home/claude/ab/crab/make_crab.py`
  - Den har egen sektorfil, så den overstyrer også `_test4_props`.
  - Reversering: slett fila.

## 12. Kombinert kandidat (props og krabber) og testprosedyre

- **Pakke:** `/home/claude/ab/combo/ZZ_RCIsland_test6_combo.wd`
  - SHA-256: `a8cef73079ebed3f4fcc8b9c9a0c3c9340285d62eb9f78fc4f7df4c2d603a4bb`
  - Sektorfila: `97afb09d86aab5f33123de27bb8e47fcd85f09e671bb5e6cdd8a407d6f6f74b7`
  - Byggeskript: `/home/claude/ab/combo/make_combo.py`
  - Krabbens klasse- og modellfiler er tatt uendret fra `_test5_crabs`.
- **Objektdiff:**
  - Mot grunnversjonen: −12 `MID_W` og +12 `PHX_*` +23 `CRAB_*`.
  - Mot props-kandidaten: bare +23 krabber.
  - Mot krabbe-kandidaten: bare de 12 vrak-props.
- **Testprosedyre:**
  - Ha bare én av `_test4`/`_test5`/`_test6` i `Mods` om gangen. De har samme sektorfil.
  - Start fra en lagring som ikke står på RC-øya, og kjør `jump 7_D03`.
- **Fil-loggen** (`E:\...\Two Worlds II\RCMusket\filelog.txt`, ny for hver økt) skal vise:
  - `Parameters\ZZ_RCCrab.par` i par-lista øverst, rundt linje 1–10
  - `Levels\MOD\Map_RC_37_B02.lnd`
  - `ActionSets\CRAB.act`/`CRAB2.act`
  - `Models\ANIMALS\CRAB_0x\CRAB_0x_1.chv` og `ANI_CRAB_0x.chm`
  - `Textures\Crab_0x.dds`
  - `models\ANIMALS\CRAB_01\ANI_CRAB_01.phs`
  - modell- og fysikkfilene til `PHX_CRATE_01/03` og `PHX_BARREL_02`. Hvilke filer klassene
    bruker, er ikke kartlagt.

## 13. Resultat for `_test6_combo` (22.12 kl. 11:37) og videre arbeid

- **Krabber: virker i spillet.** Fil-loggen viser:
  - linje 6: `Parameters\ZZ_RCCrab.par`
  - linje 34494 og 34623: `ActionSets\CRAB2.act`/`CRAB.act`
  - linje 35021: `models\ANIMALS\CRAB_01\ANI_CRAB_01.phs`
  - linje 35396–35399: `CRAB_02_1.chv` og `ANI_CRAB_02.chm`
  - linje 35786: `textures\crab_02.dds`
- **Props: lastes, men henger i lufta til de blir berørt.** Loggen viser
  `models\phx\set_01\phx_barrel_02/phx_crate_01/phx_crate_03` (.vdf/.phs).
- **Felt 3 i props-klassene:**
  - Kasser og tønner har 0.
  - 256 finnes bare på stiger, staver, «carriable long» og flåter, altså lange gjenstander som
    bæres. Det er ikke et flyteflagg.
- **TW2 har en «vekk området»-mekanisme:**
  - `0x5c4ee0(objekt)` er `physX.ReportSceneChangedDynamicPhysics`, som er på som standard.
  - Den kaller `0x5c4b90` → `0x5c98b0`. Den utvider et skittent rektangel og setter `0xddd14c`.
  - Rektangelet behandles i `0x5c7268`.
  - Ikke sporet ferdig: at behandlingen vekker dynamiske aktører.
- **Etter testen:** propsene flyter når de berøres. De sover fra start og sto litt over vannet. Det
  er bekreftet at «vekk området»-mekanismen (`0x5c7268` → `0x501890`) bare varsler
  karakterkontrollere (`[enhet+0x954]`), ikke props. Den kan ikke brukes.
- **`_test7_combo2`:** `/home/claude/ab/combo2/ZZ_RCIsland_test7_combo2.wd`
  - SHA-256: `dd91545f3fe2b412c55a6def6e2f75a5897913bd336bfb4a1cb920ed66fed60a`
  - Sektorfila: `e1c30ffe…`
  - Byggeskript: `/home/claude/ab/combo2/make_combo2.py`. Bruker `lndconv.PHX_Z`; den gamle utgaven ligger i
    `/home/claude/ab/lndconv_before_phxz.py`.
  - Endringen: senteret i hver prop-form ligger på vannlinja 24.0625. Senterhøyden er hentet fra
    TW2s egne `.phs`: CRATE_01 3.089, CRATE_03 5.019, BARREL_02 4.017. Det gir z = 20.97, 19.04 og
    20.05.
  - Objektdiff mot `_test6`: bare z og b i de 12 props-postene er endret.
- **Åpent:** å vekke propsene ved lasting, slik at de vugger fra start, krever en exe-endring.
  `NxBodyDesc.wakeUpCounter` står på 0.4 i aktørbyggeren (`0xa125e3`/`0xa125eb`). Hvorfor de
  sovner, er ikke sporet.

## 14. Props som sover: kodesporet (22.12)

**Bekreftet i koden:**
- `_test7_combo2` (props lagt lavere): de henger fortsatt til de blir berørt.
- «Vekk området»-banen vekker **ikke** props:
  - Kjeden er `0x5c4ee0` (`ReportSceneChangedDynamicPhysics`) → `0x5c4b90` → `0x5c98b0`.
  - Den utvider bare et skittent rektangel og setter `0xddd14c`.
  - `0x5c7268` går så gjennom enhetene i kartrutene og kaller `0x501890`.
  - Den bruker `[enhet+0x954]` (karakterkontrolleren) og kaller vtable +0x2c på den. Den varsler
    bare figurer.
- **PhysX 2.8.3, vtable for NpActor** (`PhysXCore.dll` 0x1020f434, RTTI `.?AVNpActor@@`):
  - Indeks 87 (+0x15c) = `wakeUp(NxReal)`. Feilstrengen er
    `"Actor::wakeUp(): wakeCounterValue must be nonnegative!"`.
  - Indeks 88 (+0x160) = `putToSleep()`.
  - Indeks 80 (+0x140) = `isSleeping`.
  - Kryssjekk: TW2 kaller +0x4c/+0x50 (`getNbShapes`/`getShapes`) på aktøren etter
    `createActor` ved `0xa13424`/`0xa13438`.
- **Aktørbyggeren `0xa124c0`** (kjeden er `0x5c8be0` → `0x5c7b40` → `0x9ff610` → `0xa13c60` →
  `0xa13bc0` → `0xa124c0`):
  - BodyDesc ligger på `[esp+0x11c]`, og `wakeUpCounter` = 0.4 (`0xa125e3`/`0xa125eb`).
  - Flagget 0x800 (`ENERGY_SLEEP_TEST`) settes.
  - Fra `.phs` hentes masse × skala, sleepLin, sleepAng, demping, solver og en byte som setter
    flagg 1 (`DISABLE_GRAVITY`).
  - `NxScene::createActor` er scene-vtable +0x1c (`0xa13384`). Aktøren ligger i eax ved `0xa13386`.
- **TW2s `PHX_CRATE_01.phs` fra 0x51:** body=1, masse 9.0, sleepLin 3.0, sleepAng 3.0, demping
  0.3/0.3, solver 4, tyngdekraft-av = 0. Tyngdekraften er altså på.
- **Ikke funnet:** noe `putToSleep`-kall i fysikkdelen av koden (0x98…–0xa1…).

**Ikke avklart:** hvorfor de sover. Det er to hypoteser:
- (a) De sovner innen 0.4 s uten at de blir simulert.
- (b) Aktøren lages først ved berøring. Konstruktøren `0x5c8be0` har en «prøv igjen»-bit 0x20 i
  `[obj+0x78]`.

**Test-exe `TwoWorlds2_RCMusket_PHXWAKE.exe`** (`/home/claude/ab/phxwake/make_phxwake.py`):
- Input: den installerte `TwoWorlds2_RCMusket.exe`, SHA-256
  `1bd07dee1187bedd1f117afbbeec711f9752009961b58ac693503a49abd3f7e1`.
- Output: SHA-256 `b8b9bee2de5302efc51e4e60bf5f774955fea3f59ab7a8910aee2db746edd031`.
- Endringen er 41 byte:
  - `0xa13386`: `8be8896c2414` → `e975ac4f0090` (jmp til kode-hulen).
  - Kode-hulen på `0xf0e000` (i `.reloc`, som var tom; musket-patchene bruker til og med
    RELOC+0x7500):
    `mov ebp,eax; mov [esp+0x14],ebp; har aktøren body ([edi+0x54])?` →
    `actor->wakeUp(60.0)` (thiscall, pushad/pushfd rundt) → `jmp 0xa1338c`.
- Vekker alle nye dynamiske aktører i 60 s. Hvert kall gjelder én aktør, og flere kall gir samme
  resultat (wakeUp setter bare telleren).
- Kalles bare på aktører med body, så PhysX-sjekken «must be dynamic» blir aldri utløst.
- Hvis propsene fortsatt henger, gjelder hypotese (b).
- Reversering: start den vanlige exe-en. Den nye fila påvirker ingenting annet.

## 15. PHXWAKE: leveranse og bevis (22.12, kl. 12)

- **Staging:** `/mnt/user-data/outputs/phxwake_staging/`. Den er også sendt som filer i chatten,
  slik at den kan lastes ned i Windows. Den inneholder:
  - `TwoWorlds2_RCMusket_PHXWAKE.exe` (b8b9bee2…d031)
  - `TwoWorlds2_RCMusket_PHXWAKE_LOG.exe` (5cf36ebe…12fe)
  - `make_phxwake.py` og `make_phxwake_log.py`
  - `README_PHXWAKE.txt` med full patch-diff og hasher
  - Ingenting er kopiert til spillmappa.
- **Input:** `E:\SteamLibrary\steamapps\common\Two Worlds II\TwoWorlds2_RCMusket.exe`
  (SHA-256 1bd07dee…f7e1), hentet med `device_stage_files`. Den lokale kopien er
  `/home/claude/ab/phxwake/input_TwoWorlds2_RCMusket.exe`.
- **Bevist fra binærfilene:**
  - Exe-en har ikke ASLR (DllCharacteristics 0x8000), og relocation-katalogen er 0/0. Faste
    adresser holder derfor.
  - `.reloc` er kjørbar (0xe0000060).
  - FLMARK finnes på 0xe9eb00 (pushad / `mov ebx,[esp+0x24]`).
  - `NpActor::wakeUp` (PhysXCore 0x100bd670) tar ett float-argument og avslutter med `ret 4`. Det er
    thiscall: this i ECX, argumentet på stakken, og metoden rydder stakken selv.
- **Opprettelsen strømmes:**
  - Rekkefølgen er `0x5c5c30` → `0x5c37c0` (budsjett per steg: shapes trekkes fra `[edi]`) →
    `0x7a9350`/`0x7a9200` (bare objekter med `[obj+8] & 0x4000`) → `0x5c8be0`/`0x5c7b40` → … →
    `0xa124c0`.
  - Ingen berøringsutløser er funnet i denne kjeden.
  - Ikke sporet: hva `0x5c5c30` velger ut (avstand eller område).

## 16. Resultat for PHXWAKE_LOG (22.12, kl. 12.11)

- **Hva Rancor så:** propsene henger fortsatt til han kommer nær eller berører dem. Deretter
  **synker de til bunnen** («litt tyngre»). Uten exe-endringen flyter de etter berøring.
- **Fil-loggen (14 248 → 39 899 linjer):**
  - Sektoren lastes på linje 7534 og 35227–35231.
  - Prop-filene (`PHX_*.vdf/.phs`) slås opp på linje 35257–36066. **Ingen** `#### PHXWAKE` kommer
    der.
  - Alle 12 `#### PHXWAKE`-linjene kommer senere, på linje 36689–36755, blandet med oppslag av
    `ANI_CRAB_01.phs`.
- **Konklusjon:**
  - De dynamiske aktørene lages ikke når sektoren lastes. De lages senere, når de strømmes inn
    (`0x5c5c30`).
  - At det er 12 kall, passer med 12 props, men loggen sier ikke hvilket objekt hvert kall gjelder.
  - Å vekke dem allerede når de lages endrer oppførselen (de synker), så PHXWAKE er **ikke** en
    løsning. Bruk den vanlige exe-en.
- **Neste diagnose (ikke laget):**
  - En logg-variant uten `wakeUp` som skriver filnavnet til fysikkobjektet hver gang det lages.
    Navnet ligger i den lokale bufferen i `0x5c8be0` før kallet `0x5c7b40` på `0x5c8d1f`.
  - Finne hvor TW2 legger på oppdrift for props. Kandidatene `addForceAtLocalPos` i
    0x98c260–0x993e10 er ennå ikke knyttet til vann.

## 17. Resultat for PHXDIAG (22.12, kl. 12.21) og PHXDIAG2

- **Hva loggen viser for PHXDIAG** (`TwoWorlds2_RCMusket_PHXDIAG.exe`, 7f8c1cb8…2409, ingen
  oppførselsendring):
  - Alle 12 `#### PHXDIAG dynamic actor created` står rett etter oppslag av
    `ANI_CRAB_01.phs`/`ani_crab_02.chm` og `Ani_bird_01.phs`, på linje 36242–36362.
  - De 12 dynamiske aktørene er altså **krabber og papegøyer, ikke props**. Det samme gjelder
    PHXWAKE-kallene.
  - PHXWAKE påvirket derfor aldri kassene og tønnene. At de sank, skyldes ikke exe-en.
  - Rancor opplever at kassene fortsatt er for tunge, også med den vanlige oppførselen.
- **Ny hypotese:** prop-aktørene lages uten body (statiske, `[edi+0x54]` = 0) eller ikke i det hele
  tatt, og blir dynamiske først ved berøring.
- **`TwoWorlds2_RCMusket_PHXDIAG2.exe`** (12925174…d064, `make_phxdiag2.py`):
  - Logger **alle** aktører («WITH body (dynamic)» / «WITHOUT body (static)»).
  - Logger filnavnet til hvert fysikkobjekt etter en egen markørlinje
    («#### PHXDIAG physics object, file:»).
  - Endrer ingenting i oppførselen.

## 18. Resultat for PHXDIAG2 (22.12, kl. 12.27) og `_test8_crates`

- **Rancor:**
  - Kasser flyter bedre enn tønner. Bruk bare kasser, og halvparten så mange.
  - Alle fysikk-props er **usynlige til han er ganske nær**, og har vært det siden første test.
  - Han måtte vekke alle props ved å berøre dem.
- **Loggen** (41 321 linjer):
  - 12 aktører **med** body, alle krabber og papegøyer (`ani_crab_01.phs`, `ani_bird_0x.phs`).
  - 569 aktører uten body (statiske).
  - `0x5c8be0` kalles for alle 12 props: 6× `PHX_BARREL_02.phs`, 4× `PHX_CRATE_03.phs`,
    2× `PHX_CRATE_01.phs`.
  - Ingen aktør logges rett etter fysikkobjektet. Det gjelder også de statiske meshene: 290 av 293
    `.phx`. PhysX-aktørene lages altså senere, i omganger.
  - Loggen kan ikke koble en enkelt aktør til en enkelt prop.
  - Kasser og tønner får ingen aktør **med** body før berøring.
- **`_test8_crates`:** `/home/claude/ab/combo3/ZZ_RCIsland_test8_crates.wd`
  - SHA-256: `782fc39d91a728ffc5296b163807d9248e359e12fce2ced352462c21bccc4f98`
  - Sektorfila: `e4da875a…`
  - Byggeskript: `make_combo3.py`
  - Bare kasser: 3× `PHX_CRATE_01` (z 20.97) og 3× `PHX_CRATE_03` (z 19.04). Annenhver RC-vrakdel
    er fjernet.
  - Alle andre objekter er identiske med `_test7`, og de 23 krabbene er med.
  - Installert i Mods. Den vinner over `_test7`.
- **Neste spor:**
  1. Hvilken radius strømmingen i `0x5c5c30` bruker. Den gjør propsene usynlige og uten fysikk på
     avstand.
  2. Hvor TW2 gjør en prop dynamisk ved berøring. Den koden kan kalles når propen lages.

## 19. Analyse 22.12: lasting av props i området og frysing (bare disassembly, ingen patch)

Merket med **Bevist** = lest direkte i disassembly. **Hypotese** = ikke bekreftet i spillet ennå.

### A. Hvilke objekter i området som lastes inn (`0x5c5c30`) – Bevist
- Radius `R = 0x411770()`:
  - Vanligvis den globale `[0xdd4888]`. Standardverdien er 800 (`0x41f428`).
  - Verdien lagres i savegame (skrives `0x41a48a`, leses `0x4202a6`).
  - Den kan settes fra skript via `0x625780` → `0x411720`.
  - I ett spesialtilfelle er den 3000 (`0x4117b1`).
- Ruter: verdensposisjon / 160 (`0x431db0`).
  - Antall ringer = R/160 + 1 (`0x4117f0`), høyst 19.
  - En rute tas med bare hvis bit 2 er satt og bit 0x10 ikke er satt (`[sector+0x574]`).
  - Prioritet = avstand pluss et ledd for synsretningen (`0x5c6030`).
- Per objekt: `0x5c37c0(obj, frame, prio, &budsjett)`.
  - For type `0x412` med flagg `0x4000` og uten `0x8000`: først `0x7a9350`.
    Den lager fysikk-wrapperen (`0x5c8be0`) og laster med budsjett (`0x5c7b40`).
  - Først når wrapper+0x78 har bit 4 satt, kalles `vt+0xe8` (strøm inn objektet).
  - Fysikk lages altså før objektet strømmes inn.
- **Konklusjon:** Utenfor R, eller før budsjettet rekker fram, finnes verken fysikk eller strømmet objekt.
  - **Hypotese:** «usynlig på avstand» og «fysikk mangler» er samme mekanisme, ikke to separate feil.
  - Det er ennå ikke bevist at det er `vt+0xe8` som gjør modellen synlig.

### B. Frysing (`CPassive`, `vt+0xe8` = `0x70a980`) – Bevist
- Kasser og tønner har type `0x10412`, klassen `CPassive` (vtable `0xc98484`).
- Når fysikken er lastet og `[obj+8]&0x8000`, kalles `0x7096a0`.
- `0x7096a0` gjør dette for hver dynamisk aktør:
  - Frys **opp** (A): `raiseBodyFlag(0x7e)`. `0x7e` = `NX_BF_FROZEN` på alle 6 akser.
    PhysX-vtable +0x164 er bekreftet med feilstrengen `Actor::raiseBodyFlag`.
  - Frys **av** (A): `wakeUp` + `clearBodyFlag(0x7e)`.
  - Kollisjon (B): `setGroup` og `raise`/`clearActorFlag(1 = NX_AF_DISABLE_COLLISION)`.
    Offset +0x64/+0x68 er bekreftet ved `or`/`and not` i `PhysXCore`.
    Når B=0: `raiseActorFlag(DISABLE_COLLISION)`.
- `B = ([obj+8]&0x2000) && !([obj+8]&0x20000) && !([obj+0xd8]&0x200000)`.
- `A = B && ([obj+0x168]==0 || ([obj+0x168])&1)`.
- `0x2000` = «aktivert». Settes av `0x61b9b0` (`vt+0x24`). `CPassive` overstyrer med `0x70a940`, som kaller `0x7096a0` på nytt.
- `0x8000` settes ved init (`0x7b6a33`) hvis `[obj+0x208]` != 0. `0x20000` settes der hvis `[obj+0x1fc]` > 0.
- Aktivering når objektet havner i en rute: `0x622b80`.
  - Rutebit 0x10 → `vt+0x24(1)`.
  - Rutebit 2 og 0x10 → `vt+0xe8(0x7fffffff, 1)`, uten budsjett.
- Rutebit 0x10 settes av `0x57ded0(enable)`. Den kalles fra `0x5c62dc` når alle objektene i ruta er strømmet inn og rutebit 1 er satt.
- Rutebit 1 settes av `0x597820` (fra `0x40fca3`) for ruter innenfor R/160 (`0x4117c0`) rundt helten.
- **Konklusjon:** Begge mekanismene styres av samme radius R og samme budsjett.
  - En prop strømmes inn frosset (`FROZEN` + ofte `DISABLE_COLLISION`).
  - Frysen løses først når ruta er ferdig og aktiv.
- **Ikke forklart ennå:** Hvorfor kassene ikke tines når ruta aktiveres, men først ved berøring.
  - Kandidater: `0x20000` / `0x200000`, `[obj+0x168]`-bit0, `[sector+0x394]` != 0 (`0x622c25`), eller rutebit 1/2 på havruter.
  - Bare logging kan avgjøre dette.

### C. RC sammenlignet med TW2 – Bevist
- RCs `game.exe` bruker PhysX 3 (strengen `PhysX3`). Den har ingen RTTI, og ingen kode med `push 0x7e` → `raiseBodyFlag`.
  - TW2-frysingen finnes altså ikke i samme form i RC. Koden kan ikke sammenlignes direkte.
- RC har også standardradius 800 (`0x59a74a: [0xf8bec4] = 0x320`).
- RCs egne `PHX_SHIPWRECK_*`-poster i `rc_37_B02.lnd`:
  - flagg 0, statusfelt 4 byte = `00000000`.
  - Ingen spesialflagg ved lasting. Vi skriver `ff` (som TW2).
- **Ikke sjekket:** RCs nivåskript for øya. Det må et eget, begrenset søk til.

### D. Foreslått loggpatch (ikke bygget)
Logger bare. Ingen endring i oppførselen. Hver linje har objektpeker og flagg, så de 6 kassene kan følges:
1. `0x7a9350` (start av fysikk for en prop):
   - logg `obj`, `[0xdd4888]` og posisjon.
   - Fila skrives på linja etter, fra den eksisterende PHXDIAG-kroken.
2. `0x7096a0` (frys/tin):
   - logg `obj`, `[obj+8]`, `[obj+0xd8]`, `*[obj+0x168]` og returadressen.
   - Returadressen viser årsaken: `0x70a9fd` innstrømming, `0x70a961` aktivering, `0x70a0a3` status, `0x70a006`/`0x70a01d`/`0x70b4f1`/`0x70b55a`/`0x70bbc3`/`0x70c5ff`.
3. `0x61b9b0` (`vt+0x24`, aktivering): logg `obj` og returadressen.
   - Viser om berøringen går via ruteaktivering (`0x622c37`) eller en annen sti.
- Posisjonsfeltet er sannsynligvis `[obj+0x5c]`/`[obj+0x60]` (`0x622c48`). Ikke bekreftet.

### E. RC-skript (sjekket 22.12) – ingen løsning der
- Søkt i:
  - `autoexecGame.con`/`autoexecCommon.con`: bare `PhysX.char.StepOffset`/`MaxStepHeight`.
  - Kompilerte `Scripts/Campaigns/*.eco`: ingen fysikk-, avstands- eller aktiveringskommandoer, bare teleport, døgntid og nivåhoder.
  - `Quests/RavensCry.qtx`. For 37_B02 inneholder den bare:
    - `OBJECT_CREATE BOTTLE_MSG 0-2`
    - `OBJECT_ADD_CHEST 2001` (penger)
    - `OBJECT_SOUND_CREATE BARREL_EXPLOSION 31531-31534`
  - `CAMPAIGN_CONFIG_1.txt`: Map37 = 3×3 med `@Sea` rundt 37_B02.
- Ingen RC-fil vekker eller aktiverer fysikkobjekter, og ingen endrer lastavstanden.
- Sidefunn: `update0.wd` har en nyere `Map_37_B02.lnd` (b401fc29…). Vi bruker versjonen fra `levels.wd` (d04d718c…).
  - Forskjellen: én `CONTAINER_01_3_RL` er byttet til `CHEST_04_10-15`.
  - Ingenting er endret for PHX-objektene.

## 20. RCs sikting opp/ned med flintlåsen i TW2 – første statiske analyse (22.12)

Physics props er satt på is.

### Funnet (fra filer og exe)
- **RC har ingen egen aimoffset/blendspace-fil.**
  - RCs sikting opp/ned med pistolen er *SCALLERS*: knokkelrotasjoner som legges på animasjonen ut fra kameraets helning.
  - Sted: `x_update0/ActionSets/HERO.act` (RC, nyeste versjon).
    - Pistol-actions: `<SCALLERS headUp="5" headDown="10"/>`. Huk: `7`/`12`.
    - Definisjoner: `<SCALLERS left-right="1" up-down="0">`, med `<SCALLER def= name=(bone) axisX/Y/Z>`.
  - def 5 (opp): `RightArm`, `Spine1`, `RightShoulder`, `Head`.
  - def 10 (ned): `Head`, `Spine3`, `Spine2`, `RightShoulder`, `RightArm`.
  - Animasjoner: `MOCAP\RAVENSCRY\PISTOL\*.chm` (i vår build: `MOD\MOCAP\`).
  - Tilstandsmaskin: `x_update0/Machines/SM_HUMAN.smt` / `x_startup/Machines/SM_HERO.smt`.
- **TW2:** `ActionSets\HERO.act` (kilde `src_base/HERO.act`). Bygges av `twx/recipes/hero_sm.py`.
  - Alle 102 SCALLERS i TW2 bruker `head="1"`. Det gjelder også muskettens sikting (`SM_STATE_Fight7Tightened` + 4 gange-states).
  - Definisjoner: def 1 (`Neck`/`Head`/`Spine`/`1`/`2`), def 2 (`Head`), def 3/4 (bein).
- **TW2-exen godtar bare def 1–4.**
  - Parseren: `0x7c81b4`/`0x7c31fe` (`dec; cmp 3; ja skip`).
  - Fire faste plasser i action set-objektet: +0x54/+0x84/+0xb4/+0xe4 (`0x7c0800`).
  - RCs def 5–14 forkastes uten feilmelding.
- **TW2 per action:** bare attributtet `head` (og `IKSet`), `0x7c5528`–`0x7c5575`.
  - Strengene `headUp`/`headDown` finnes ikke i TW2-exen. De finnes i RCs `game.exe` (`0xa1419c`/`0xa14190`).
- **Vår build i dag:**
  - `STATE_MOD_PistolArmed` har ingen SCALLERS.
  - De fire `STATE_MOD_PistolWalk*` har RCs `headUp="5" headDown="10"`, som TW2 ignorerer. Flintlåsen har altså ingen sikting opp/ned i dag.
  - Musketten har TW2s egen `head="1"`.
- **Skjelett:** Alle 38 knoklene i RCs `PISTOL_IDLE.chm` finnes med samme navn i TW2s `models\mocap\bindpose.chm`. Det gjelder også alle knoklene i def 5/10.
- **Filformat:** `.chm` og `.act`-XML er samme motorfamilie. RCs pistolanimasjoner spiller allerede på TW2-helten.
  - `SCALLER`-linjene (`name`, `axisX`/`Y`/`Z`) leses av begge exe-ene.

### Ukjent
- Hvordan TW2 bruker én def ved kjøring: fortegn og skala for opp mot ned, og hva `left-right=1` / `up-down=0` betyr.
- Om aksene X/Y/Z betyr det samme i TW2 og RC.
- Om def 2 i `HERO.act` brukes hardkodet av motoren, f.eks. til å se på noen under dialog. Ingen hero-action viser til den.
- RC bruker egne definisjoner for opp og ned. I TW2 må det trolig bli én felles def, speilet.

### Tryggeste neste offline-sjekk
1. Finn koden i TW2 som bruker SCALLERS ved kjøring (via lagringsfeltet for `head` i action-objektet). Avklar fortegn/skala og akser.
2. Sjekk om noe i exe-en bruker def-plass 2 direkte.
- Hvis def 2 er ledig: én ny def 2 i `HERO.act` med verdier fra RCs def 5/10, og `head="2"` bare på `STATE_MOD_Pistol*`.
  - Ingen global endring.
  - Angres ved å fjerne én attributt eller én blokk.

## 21. Hvordan TW2 bruker SCALLERS ved kjøring (statisk analyse 22.12)

### Bevist (TW2-exe)
- **Per action:**
  - `head` parses ved `0x7c942d`. Den lagres i `action+0x114` via `0x828e80`, og leses bare av `0x828e90`.
  - Den eneste som bruker den ved kjøring er `0x7c1c22`, i bruksfunksjonen `0x7c1320`. Denne kalles bare fra `0x7a3bd5`.
- **Valg av sett:**
  - `0x7bf0e0(head)` er eneste kaller. Ingen datareferanser, altså ingen vtable.
  - 1→+0x54, 2→+0x84, 3→+0xb4, 4→+0xe4. 0 og >4 → sett 1.
  - Ingen andre steder i exe-en velger et sett.
  - **Sett 2 i HERO.act brukes bare hvis en hero-action har `head="2"`. I dag gjør ingen det.**
  - Settene hører til hver `.act`-fil for seg, så andre filer (HUMAN osv.) påvirkes ikke.
- **Formel**, når aktiv (`0x7c21b7`–`0x7c22d2`):
  - per knokkel `i` i settet:
    - `ut[i].akse[ud] = −(pitch × def[i].akse[ud])`
    - `ut[i].akse[lr] = yaw × def[i].akse[lr]`
  - `ud` = `up-down` fra toppen av blokken, lagret i `+0x1a0`. HERO.act har 0, altså X.
  - `lr` = `left-right`, lagret i `+0x19c`. HERO.act har 1, altså Y.
  - `pitch`/`yaw` = to floats fra `0xa9bc60(unit+0x188)`. Enheten er ikke avklart.
  - Når settet ikke er aktivt, toner verdiene ut med faktoren (1−t), ved `0x7c22dd`.
- **Konsekvenser:**
  - TW2 bruker **bare axisX for pitch og axisY for yaw.** axisZ brukes ikke i denne formelen.
  - Opp og ned er **symmetrisk**: samme def med motsatt fortegn. Det finnes ingen egen def for ned.
- RC har samme blokktopp (`left-right="1" up-down="0"`), og X/Y har trolig samme betydning.
  - RCs def 5/10 har store axisZ-verdier på skulder og arm: `Spine1` −17.3, `RightShoulder` −25/−18, `RightArm` −9/−15. **Disse går tapt i TW2.**

### Usikkert / ikke bevist
- Om RC bruker axisZ (sammen med pitch) og hvordan den skalerer `headUp`/`headDown`. RC-exen er ikke reversert.
- Enheten på pitch (radianer eller normalisert), og hvor stor vinkelen blir i praksis.
- Om knoklenes lokale X-akse gir riktig bevegelse opp/ned for skulder og arm uten Z. Dette er hovedrisikoen, og det eneste spilltesten må svare på.
- Standardverdien av `action+0x114` når en action ikke har SCALLERS. Trolig 0, altså sett 1. Det påvirker uansett ikke sett 2.

### Avhengigheter
- `twx/recipes/hero_sm.py`
  - leser `src_base/HERO.act` (TW2) og RCs `HERO.act` (pistol-gange)
  - skriver `ActionSets\HERO.act` til `ZZ_RCMusket.wd`
- Endres:
  - `HERO.act`: `<SCALLERS>`-blokken, def 2, 4 linjer.
  - 6 pistol-actions: `STATE_MOD_PistolArmed`, `STATE_MOD_PistolShoot` og de fire `STATE_MOD_PistolWalk*`.
- Endres ikke: `hero.smt`, exe, `.chm`, andre actions, musket, armbrøst, `ZZ_RCMusket.wd`.

### Plan for endringen (ikke utført)
1. Bytt ut TW2s def 2 (`Head axisY −50`, ubrukt) med 6 knokler.
   - X = snittet av RCs def 5 og def 10: `Head` −29.9, `Spine1` −7.5, `Spine2` −2.16, `Spine3` −3.62, `RightShoulder` −14.5, `RightArm` −2.13.
   - Y = TW2s def 1 for de samme knoklene (`Head` −50, `Spine1`/`Spine2` −9), slik at vridningen til siden blir som med musketten.
2. Legg `<SCALLERS head="2" />` til `STATE_MOD_PistolArmed` og `STATE_MOD_PistolShoot`.
3. Bytt `headUp="5" headDown="10"` med `head="2"` i de fire `STATE_MOD_PistolWalk*`.
4. Pakk bare `HERO.act` i en ny staging-pakke, `ZZ_RCMusket_aim.wd`, som vinner over `ZZ_RCMusket.wd`.
   - Angring = fjern den ene fila.

### Statiske kontroller før spilltest
- XML-en er gyldig.
- Alle `def` ≤ 4, og alle knokkelnavn i def 2 finnes i `bindpose.chm`.
- `head="2"` finnes bare på de 6 `STATE_MOD_Pistol*`. Det er 102 `head="1"`, uendret.
- Ingen `headUp` eller `headDown` igjen.
- Diff mot nåværende HERO.act: bare def 2-linjene og 6 SCALLERS-linjer.
- `hero.smt` og exe er byte-identiske.
- TW2s `.wd`-leser åpner pakka, og `HERO.act` i den er identisk med den genererte.

### Én spilltest (bare hvis alt over består)
1. Flintlås: siktestilling, se opp/ned og til siden, gå, skyt.
2. Musket og armbrøst: sikt opp/ned. Skal være uendret.

## 22. Staging-kandidat `ZZ_RCMusket_aim.wd` (22.12, ikke installert)

- **Skript:** `/home/claude/ab/aim/make_aim.py`.
  - Input: `ActionSets\HERO.act` fra installert `ZZ_RCMusket.wd` (2bed4ae7…).
    - `HERO.act` 2a5e71a3… (= `mod2`-builden)
    - `hero.smt` 9c30928f…
  - RC: `x_update0/ActionSets/HERO.act`.
- **Output:**
  - `/home/claude/ab/aim/out/`, kopiert til `/mnt/user-data/outputs/aim_staging/`.
  - Ikke kopiert til PC-en eller Mods.
  - `HERO.act` 2b6a6233…
  - `ZZ_RCMusket_aim.wd` `96e0fbbd7da6b9e0c8715dbf62d67a708c6c614ac1602e02767b5cb2e8b80536`, 124 928 B. Inneholder bare `ActionSets\HERO.act`.
- **Diff:** `out/HERO.act.diff`, 17 linjer.
  - def 2: 1 linje ut, 6 inn.
  - 4 × `headUp/headDown` → `head="2"`.
  - 2 × `<SCALLERS head="2" />` lagt til (`PistolArmed`, `PistolShoot`).
- **Verdier for def 2:**
  - X = snittet av RCs def 5 og def 10, avrundet halv-opp: `Head` −29.90, `Spine1` −7.50, `Spine2` −2.16, `Spine3` −3.62, `RightShoulder` −14.50, `RightArm` −2.13.
  - Y = TW2s def 1: `Head` −50, `Spine1`/`Spine2` −9.
- **20/20 statiske kontroller bestått:**
  - Mål og avgrensning:
    - De 6 målene er alle `STATE_MOD_Pistol*` i `hero.smt`.
    - Ingen andre actions spiller PISTOL-animasjoner.
    - Alle 5 veiene inn krever `lie>0.5`.
  - Verdier:
    - Verdiene stemmer med snittet.
    - Fortegnet er likt TW2s def 1 og RCs def 5/10.
  - Definisjoner:
    - TW2s gamle def 2 var én `Head`-linje, og ingen action brukte `head="2"`.
    - Alle def er 1–4. def 1, 3 og 4 er uendret.
    - Alle knoklene i def 2 finnes i `bindpose.chm`.
  - Actions:
    - XML-en er gyldig.
    - `head="2"` står bare på de 6. Det er fortsatt 102 `head="1"`.
    - Ingen `headUp`/`headDown` igjen.
    - Samme liste over actions. Alle andre actions er byte-identiske.
    - Diffen har nøyaktig de forventede linjene.
  - Pakke:
    - TW2s `.wd`-leser leser pakka, og innholdet er identisk.
    - Den sorteres etter `ZZ_RCMusket.wd`.
    - `hero.smt` er ikke med.
- **Ikke statisk avklart:**
  - Om armen peker riktig opp/ned uten axisZ.
  - Om vinkelen blir passe stor (enheten på pitch).
  - Vridningen til siden er lavere enn med musketten: def 1 har også `Neck` −15 og `Spine` −9 på Y. De er ikke med etter planen.
- **Angring:** fjern `WDFiles\Mods\ZZ_RCMusket_aim.wd`. Da gjelder installert `HERO.act` igjen.

## 23. Testresultat for `ZZ_RCMusket_aim.wd` (22.12): ingen synlig sikting med flintlåsen

**Rancor:** ingen synlig sikting opp/ned med flintlåsen. Musketten var normal.

### Kontrollert
1. **Installert pakke**
   - `WDFiles\Mods\ZZ_RCMusket_aim.wd`, 124 928 B, SHA `96e0fbbd…` (sjekket på PC-en etter kopiering). Identisk med staging.
   - `ZZ_RCMusket.wd` er uendret (2bed4ae7…).
   - `filelog.txt` (endret etter at pakken ble installert) viser `ActionSets\HERO.act` lest 7 ganger, `MOD_FLINTLOCK_01.vdf` og `PISTOL_*.chm`.
     - Fila lastes, og flintlåsen var utstyrt.
     - Loggen viser ikke *hvilket* arkiv som leverte fila.
   - Rekkefølge: `_aim` sorteres etter `ZZ_RCMusket.wd` og er nyest.
     - Begge regler vi har sett («senere navn» og «nyest») gir `_aim` forrang.
     - Hvilken regel exen faktisk bruker, er ikke bevist (`0x419f5d` `_findfirst`/`_findnext` → liste → montering).
2. **Tilstand**
   - Ingen logg viser state-navn.
   - Bare `STATE_MOD_PistolArmed` spiller `PISTOL_IDLE.chm`.
   - RCs pistolstilling som Rancor så = `PistolArmed`. Gange = `STATE_MOD_PistolWalk*`.
3. **Exe – bevist:** Action-konstruktøren setter `head`-feltet til 0 (`0x82bd3b xor edi,edi` → `0x82bf77 mov [esi+0x114],edi`).
   - `0x7bf0e0(0)` gir sett 1.
   - **Pistol-actions uten gyldig SCALLERS brukte altså allerede TW2s sett 1 før endringen.** Det gjelder `Armed`/`Shoot` og gangene med `headUp`/`headDown`, som TW2 ignorerer.
   - Sett 1 (hode/nakke X −30) står også på idle, gange, snakking og løping (102 actions).
   - Sett 1 er den generelle hode-/kameraretningen. Det er ikke muskettens sikting.
4. **Diff**
   - Den nye `HERO.act` erstatter for pistol-actions sett 1 (`Head` X −30, `Neck` X −30) med sett 2.
   - Sett 2: `Head` X −29.9, `Neck` 0, små rygg-verdier, `RightShoulder` −14.5, `RightArm` −2.13.
   - Formelen (§21) ignorerer axisZ. Der lå det meste av RCs armbevegelse.
   - Visuelt er forskjellen bare litt skulder og mindre nakke, og nesten umulig å se.

### Konklusjon (sannsynlig, ikke bevist)
- Det er et **reelt negativt resultat for SCALLERS-veien**. Mest sannsynlig var det ikke feil pakke.
- TW2 SCALLERS kan bare gi små rotasjoner i X (pitch) og Y (yaw) per knokkel. Det gir ikke RC-aktig armsikting.
- Muskettens synlige sikting opp/ned kommer da sannsynligvis fra en annen mekanisme i exen eller animasjonen (f.eks. egne opp/ned-animasjoner eller hardkodet ryggbøy for avstandsvåpen).
- RC-flintlåsen må koble seg på *den* mekanismen.

### Minste statiske sjekker
- **A (avgjør pakkespørsmålet):** les `0x419f5d`–monteringsrekkefølgen og VFS-oppslaget. Avklar om første eller siste arkiv med samme filnavn vinner.
- **B (avgjør veien videre):** finn hvordan muskettens/armbrøstens sikting opp/ned lages. Sjekk `Fight7Tightened`-actionen (`FIGHT7_TIGHTENED.chm`, ingen egne opp/ned-filer?) og exe-kode som leser kamerahelningen for `GROUP_STRIKE_MOVE`/avstandsvåpen.

## 24. Korrigering: RCs armsikting mot siktekorset er SCALLERS (bevist fra RC-filer)

- Målet er RCs flintlås der høyre arm peker mot spillerens siktekors. Muskettens sikting er ikke relevant (den har ingen blend-animasjoner).
- RC har **ingen egne opp/ned-animasjoner** for pistolen.
  - `MOCAP\RAVENSCRY\PISTOL\` har 25 filer: idle, gange, huk, arming, reload, shoot, block. Ingen aim up/down.
- RCs egen konfig bekrefter mekanismen (`x_update0/Parameters/autoexecGame.con` linje 492–518, polske kommentarer):
  - `Hero.Pistol.AimingOrientTime 0.0`: hvor raskt figuren roterer mot kameraet. Sidesikting gjøres ved å vri hele kroppen.
  - `Hero.Pistol.AimingRangeH 0`: «horisontal scaler, nå ubrukt».
  - `Hero.Pistol.AimingRangeV 0.1`: rekkevidden til den vertikale scaleren.
  - `AimingDamp 0.2` og `AimingTimer 0.5`: hvor raskt scaleren endres.
  - `AimingAngleVMulUp 1` og `AimingAngleVMulDown 1`: multiplikator for sikting opp og ned. Dette er `headUp`/`headDown`, altså def 5/10.
  - `AimingLookAtDist 100`, `AimingLookAtAddZ 0`: siktepunktet ligger 100 enheter fram i kameraretningen.
  - `AimingHeightMul 0.8`: siktingen beregnes fra 0.8 × heltens høyde.
  - `ShootingAddAngle 0.16`, `AddAngleDamp 0.08`: lett ekstra vridning av modellen.
  - `camera.Pistol.*` i `autoexecCommon.con`: egen kameramodus.
- Variabelnavnene finnes i RCs `game.exe` (50 `Pistol.*`). TW2-exen har ingen av dem.
- **Hvorfor `_aim`-testen ikke ga synlig armsikting** (statisk vurdering):
  1. TW2 bruker bare axisX/axisY (§21). RCs def 5/10 legger mye av skulder- og armbevegelsen i axisZ (`RightShoulder` Z −25/−18, `RightArm` −9/−15, `Spine1` −17.3).
  2. TW2 har ett speilet sett. RC har egne sett for opp og ned med multiplikatorer.
  3. TW2s input er den generelle hode/blikk-vektoren (`0xa9bc60(+0x188)`), ikke RCs pistol-vinkel mot siktepunktet. Hvor stor den er i pistoltilstanden er ukjent.
- **Konsekvens:** Det er de riktige RC-dataene (def 5/10). Men TW2s runtime kan ikke gjengi dem uten en exe-endring i bruksfunksjonen (`0x7c21ee`–`0x7c22d2`): XYZ, valg mellom opp- og ned-sett, og pitch-input fra kameraet.

### Neste statiske sjekk (foreslått)
1. RC-exe: finn bruken av `headUp`/`headDown` og `Pistol.AimingRangeV`. Bekreft at RC bruker XYZ og hvordan vinkelen beregnes.
2. TW2-exe: finn hva som skriver `+0x188`-vektoren for helten, og om den følger kamerahelningen i pistoltilstanden.

## 25. RC og TW2 sammenlignet: armsikting med SCALLERS (statisk, 22.12)

**Status:** `ZZ_RCMusket_aim.wd` er fortsatt installert i Mods fra testen. Den skal ikke slettes før det er tatt en konkret beslutning om tilbakerulling.

### RC – bevist i `game.exe`
1. **Parsing per action:** `0x98b6f0`–`0x98b7a5`.
   - `head` setter både opp- og ned-sett. `headUp`/`headDown` overstyrer hver for seg.
   - Lagres i `action+0x10c` (opp) og `+0x110` (ned) via `0x9cc120`/`0x9cc140`. Lesere: `0x9cc130`/`0x9cc150`.
2. **Den eneste brukeren:** `0x986320` (`0x98639d`/`0x9863a6`).
3. **Valg av sett:**
   - Retningen fra siktepunktet normaliseres. Prikkprodukt + `acos` (`0xb4a926`) gir vinkelen.
   - Hvis retningens z < 0 (sikter ned), settes flagget `[esp+0x2e]` (`0x986866`–`0x986870`). Da brukes ned-settet, ellers opp-settet (`0x986908`–`0x986930`).
   - RC kan ha flere enn 4 sett. Plass `actionset+0x44+n*16`, `0x98696e`–`0x986982`.
4. **Vekt:**
   - Vinkelen dempes (`0xb94eb0`/`0xb94f20`/`0xb95000` på `unit+0x2d4`/`+0x2bc`) til to skalarer `[esp+0x50]`/`[esp+0x54]`.
5. **Bruk:** For hver knokkel multipliseres **alle tre akser (+0x18/+0x1c/+0x20 i en knokkelpost på 0x38 byte)** med samme vekt (`0x986e85`–`0x986f11`, utrullet 4 knokler om gangen).
   - Opp- og ned-settene har begge negative fortegn. Vekten er altså størrelsen på vinkelen, og settet bestemmer retningen.
- **Ikke sporet (hypotese):**
  - Hvordan `Hero.Pistol.AimingRangeV`/`VMulUp`/`VMulDown`/`LookAtDist`/`HeightMul` kobles inn i vekten og siktepunktet. Strengene registreres ved `0xd9ade4` osv. De globale variablene er ikke fulgt videre.

### TW2 – bevist i exen
1. `head` lagres i `action+0x114`, standard 0 (`0x82bf77`). 0 eller >4 gir sett 1 (`0x7bf0e0`).
   - **Sett 2, 3 og 4 i HERO.act brukes bare hvis en action viser til dem.** Den eneste som kaller er `0x7c1c2e`.
   - Ingen hero-action gjør det, så ben-settene 3/4 er også ubrukte.
2. **Input:** `0x7c1320` regner selv ut et blikkpunkt (`0x7c1f35`–`0x7c2086`: `0x4314a0`/`0x461220`/`0x4dc4c0`, klemt mot `[desc+0x1c]`).
   - Det gir (pitch, yaw) i `[esp+0x80]`/`[esp+0x84]`. Dette dempes inn i `ctrl+0x188` (`0xa9bce0`/`0xa9b840`/`0xa9b9b0`).
   - Den eneste andre skriveren er en kopifunksjon (`0x7a45e0`).
3. **Formel** (`0x7c21ee`–`0x7c22d2`): `X = −pitch·def.X`, `Y = yaw·def.Y`. Z brukes ikke. Ett sett, speilet.
- **Hypotese:**
  - At blikkpunktet for helten er kameraets mål, slik at pitch følger kameraet også i pistoltilstanden.
  - Enheten (radianer?), og om klemmen `[desc+0x1c]` begrenser vinkelen.

### Minste flintlås-avgrensede endring (forslag, ikke bygget)
- **Data (HERO.act):**
  - def 2 = RCs def 5 (opp), alle tre akser.
  - def 3 = RCs def 10 (ned), alle tre akser. TW2s ubrukte ben-sett 3 erstattes.
  - `head="2"` bare på de 6 `STATE_MOD_Pistol*` (som i `_aim`).
- **Exe:** én krok i bruksløkka `0x7c21b7`–`0x7c22d2`.
  - Bare når actionens head == 2. Det er kun flintlåsen, siden alt annet har 0/1.
  - Bruk RCs formel: sett = pitch ≥ 0 ? def 2 : def 3, `vekt = |pitch|·k`, `ut.xyz = def.xyz·vekt`.
  - For alle andre actions kjøres den originale koden urørt. Musketten, armbrøsten og NPC-er påvirkes ikke.
- **Tilbakerulling:** fjern `ZZ_RCMusket_aim.wd` og bruk den forrige exen.
- **Åpne punkter før bygging:**
  1. Fortegn og skala `k`: TW2-pitch (enhet?) mot RCs vinkel. Må avledes fra `0x7c1f35`–`0x7c2086` og RCs vekt.
  2. Kodeplass og registerbruk i løkka (kodehulen i `.reloc`, `0xf0d3c2`+, som musketten bruker).
  3. Om gange-actionene med `AACO_NEVER` (fra RC) skal beholde den. Vridning til siden tar kroppen seg av: `Armed` har `AACO_ALWAYS_EXT`, og RC har `AimingRangeH 0`.

## 26. Patch-plan for RC-armsikting (statisk, 22.12) – ikke bygget

**Status:** `ZZ_RCMusket_aim.wd` ligger fortsatt urørt i Mods.

### Rettelse av §21/§23 (bevist)
- I løkka over knoklene (`0x7c218a`–`0x7c2570`) står actionens `head` i `[esp+0x3c]`. Den skrives ved `0x7c1c2a` etter `push`, altså samme ramme.
- `0x7c21ae cmp [esp+0x3c],0 / je 0x7c22dd`: head 0 (actions uten SCALLERS) går rett til uttoning.
  - **Pistol-actions uten gyldig SCALLERS fikk altså ingen skalering. De fikk ikke sett 1.**
- Det aktive leddet krever i tillegg `[esp+0x1f]` != 0 (`0x7c21bd`). Det betyr at et **blikkmål er aktivt**: et av fire slots i `ctrl+0x6c/0x94/0xbc/0xe4`, med tidtaker (`0x7c1cc7`–`0x7c1d9e`).
- Uten blikkmål tones verdiene ut mot 0.
- **Sannsynlig grunn til at `_aim`-testen ikke viste noe** (hypotese): Helten har ikke noe aktivt blikkmål i pistolstillingen, så pitch = 0. TW2-pitch er blikkmål-styrt, ikke kamerastyrt.

### Pitch i TW2 (bevist, `0x7c1ff9`–`0x7c2086`)
- `pitch = acos(cos) · 0.6369426 (≈2/π, 0xca4930)`, altså normalisert slik at 90° gir 1.0.
- Fortegnet er −1 når målet er over (`[esp+0x4f]` settes når målvektorens z < 0).
- Bruken `X = −pitch·def.X` gir at sikting opp blir `+(vinkel/90°)·def.X`.

### RC-vekt (delvis bevist)
- Alle tre aksene ganges med én vekt (`0x986e85`). Opp/ned velges på z-fortegnet (`0x986866`).
- At vekten har fortegn (negativ ned) er *utledet*: RCs def 5 og def 10 har samme fortegn, og ellers ville «ned» rotert samme vei som «opp». Det er ikke lest direkte i koden.

### Hvem bruker head=2 (verifisert)
- Installert `_aim`-`HERO.act` (`2b6a6233…`): `head="2"` står bare på disse 6:
  - `STATE_MOD_PistolArmed`, `PistolShoot`, `PistolWalkFwd`, `PistolWalkBack`, `PistolWalkLeft`, `PistolWalkRight`
  - Ellers 102 × `head="1"`.
- TW2 Startup, 79 `.act`: bare `head="1"` (441) og én `head="1" IKSet="0"`.
- Modpakkene: `CRAB.act`/`CRAB2.act` bruker `headUp`/`headDown`, som TW2 ignorerer (head 0).
- **Ikke verifisert:** `.act`-filer i TW2s DLC/Update-arkiver på PC-en, som ikke er pakket ut her.
- Sett 3/4 i `HERO.act` er ubrukte. `0x7bf0e0` er den eneste som velger sett, og ingen hero-action har head 3/4.

### Kodeplass (bevist i installert exe 1bd07dee…)
- Krok: `0x7c21ae` (fil `0x3c15ae`). Original: `83 7c 24 3c 00 | 89 44 24 2c | 0f 84 20 01 00 00`.
  - De første 9 byte (`cmp` + `mov`) erstattes med `jmp cave` + 4 × `nop`.
  - `je 0x7c22dd` ved `0x7c21b7` blir stående.
- Kodehule: `0xf0e000` (fil `0xa86e00`), i null-området `0xf0d3c2`–`0xf1be00` (0xea3e B).
  - `.reloc` er kjørbar (`0xe0000060`), og relokasjonskatalogen er 0/0.
  - Musket-patchene bruker `.reloc` opp til `+0x7500` = `0xea0500`.
- Løkkeøkning: `0x7c2561` (`add [esp+0x18],0xe; add [esp+0x14],0x38; inc ebx; cmp ebx,[esp+0x20]; jb 0x7c21a0`).

### Registre ved kroken (bevist fra løkka)
- `edi` = action set: `0x7bf0e0` kalles med `ecx=edi`, og `[edi+0x1a0]` er topp-flagget. `[edi+0x84]` = sett 2 og `[edi+0xb4]` = sett 3. Hvert sett er en vektor `[+0xc]` (begin) / `[+0x10]` (end), med poster på 0x38 B.
- `esi` = `ctrl+0x140`. Utvektoren er `[esi+0xc]`/`[esi+0x10]`, poster på 0x38 B. Aksene ligger på +0x18/+0x1c/+0x20.
- `ebx` = knokkelindeks, `[esp+0x14]` = indeks·0x38, `[esp+0x20]` = antall (fra settet til head).
- `eax` = peker til (pitch, yaw) fra `0xa9bc60`.

### Cave (pseudo-asm, ikke assemblert)
```
cave:  mov [esp+0x2c], eax              ; original
       cmp dword ptr [esp+0x3c], 2       ; bare flintlåsens actions
       je  fl
       cmp dword ptr [esp+0x3c], 0       ; original sammenligning, flagg til je
       jmp 0x7c21b7
fl:    pushad ; lagre xmm0-2 på stakken (offsets +0x20/+0x30 justeres)
       ; sikkerhet: antall(sett2)==antall(sett3)==[esp+0x20]  og  ebx < antall(ut)  ellers -> orig
       fld  [0xdd701c]                   ; kameraets fremover.z (rad 1 i 0xdd7004)
       ; vinkel = asin(z) = fpatan(z, sqrt(1-z^2)) ; w = vinkel*0.6369426 (som TW2)
       ; ecx = w>=0 ? [edi+0x84] : [edi+0xb4]           (opp: sett 2, ned: sett 3)
       ; def = [ecx+0xc]+[esp+0x14] ; ut = [esi+0xc]+[esp+0x14]
       ; ut.x=w*def.x ; ut.y=w*def.y ; ut.z=w*def.z     (alle tre akser, som RC 0x986e85)
       ; gjenopprett xmm/pushad -> jmp 0x7c2561
```
- Avgrensning: bare head == 2, altså de 6 flintlåstilstandene i `HERO.act`.
- Head 0 og 1 (alle andre actions, musket, armbrøst, NPC-er) går den originale veien uendret.
- Opp/ned: fortegnet til kameraets z.
- Utgang fra tilstanden: motorens egen uttoning (head ≠ 2).

### Data (HERO.act, fra installert `_aim`)
- def 2 = RCs def 5 (opp), alle tre akser.
- def 3 (TW2s ubrukte venstre-ben-sett) = RCs def 10 (ned).
- Begge settene får de samme 6 knoklene i samme rekkefølge: `Head`, `Spine1`, `Spine2`, `Spine3`, `RightShoulder`, `RightArm`. Knokler som mangler i et sett skrives med `axisX="0.00"`.
- `head="2"` står allerede på de 6. Def 1 og 4 og alt annet er uendret.

### Gangeanimasjoner (bevist)
- De 4 `PistolWalk*` har `AACO_NEVER`. Sidesikting gjøres av flintlås-exen: cave 3/6 vrir heltens matrise mot kamera-yaw `0xdd7088` i pistoltilstandene `794`/`797`–`801`.
- RC har `AimingRangeH 0`, altså ingen horisontal scaler. Ingen endring trengs.

### Ikke bekreftet før patching
1. At kameraets fremover.z (`0xdd701c`) har positivt fortegn opp. Verden har z opp, og musket-strålen bruker raden. Det må likevel sjekkes i emulert test med kjente matriser.
2. RCs vekt med fortegn (se over). Skala k = 1 (TW2-normalisering) er et valg, ikke kopiert fra RC.
3. At x87-stakken har ledig plass ved `0x7c21ae`, og at ingen xmm-registre er levende over løkka. Caven lagrer dem uansett.
4. At utvektoren følger størrelsen på settet. Observert: `_aim`-testen byttet mellom def 1 (5 knokler) og def 2 (6 knokler) uten krasj, og uttoningen indekserer også med `[esp+0x20]`. Ikke lest i koden.
5. DLC-/Update-`.act` med head=2 er ikke sjekket.
6. Ingen demping: armen følger kameraet direkte. RC demper med 0.2.

### Statiske kontroller før test
- Assemblering.
- Original-byte på kroken og null i caven.
- Disassembly av alle hopp-mål.
- Emulering av caven (unicorn, som `nxcook`) med syntetiske strukturer:
  - head 0/1/2
  - kamera z = +0.5/−0.5/0
  - antall som ikke stemmer
  - Forventet: riktig sett, `w·xyz`, og originalvei for 0/1.
- Exe-diff: bare 9 byte på kroken + caven.
- HERO.act-diff mot `_aim`: bare def 2/def 3-linjene.
- Testfiler:
  - eget `TwoWorlds2_RCMusket_AIM.exe` ved siden av den vanlige exen
  - egen pakke `ZZ_RCMusket_aim2.wd`
- **Tilbakerulling:** vanlig exe + fjern `_aim2`/`_aim`.

## 27. De to usikre punktene (22.12) – status før bygging

Kandidaten er **ikke bygget**. Vi stoppet etter avklaringen, som avtalt.

### 1. Kameraets z: fortegn og akse – BEVIST
- TW2s egen siktekors-raycast `0x50f451`–`0x50f512`:
  - lokal vektor `v = (0, 1, 0, 1)` (`[esp+0x20]` = 0, `+0x24` = 1.0, `+0x28` = 0)
  - `0x431f40(0xdd7004, v)` = `v.x·rad0 + v.y·rad1 + v.z·rad2`, altså **rad 1** (`0xdd7014`/`18`/`1c`)
  - strålen går fra kameraposisjonen `0xdd7054` (`0x50f475`) utover. Det brukes til å treffe der siktekorset peker (`0x587b80`).
- Rad 1 er altså kameraets fremover-retning med positivt fortegn.
- Verden har z opp: terreng, vann (24.06) og objektenes z er høyde, se §§ om kollisjon.
- **`[0xdd701c]` = sin(kamerahelning), positiv når man ser opp.**

### 2. Bone-lista og antallet i settet – IKKE trygt i dagens motor (bevist)
- Utlista `ctrl+0x140` (begin `+0xc`, end `+0x10`, poster på 0x38) fylles bare når den er **tom** (`0x7c20f7` → `0x7c2109`–`0x7c2188`, `push_back` `0xb5ab40`).
  - Kopien er ren `rep movsd` (`0xb594c0`), altså POD.
  - Etterpå løper løkka til `[esp+0x20]` = antallet i *nåværende* sett, med grensesjekk (`cmp ebx,eax / jb / call 0xbb3c41`).
- `0xbb3c41` → `_invalid_parameter`. TW2 har installert egen handler `0xa74740` (`0xa748a4`/`0xa74bc2`).
  - Den logger «Invalid parameter handler: …» og **returnerer** (`0xa7483c`).
  - Koden fortsetter da med indeksen utenfor lista (f.eks. uttoning `0x7c22ff`–`0x7c255c` skriver `[out+i·0x38+0x18]`).
- Ingen nullstilling av lista ved bytte av sett er funnet i kontrolleren:
  - `0x7a48d0` sletter lista, men bare fra `0x43777c`/`0x444625`/`0x7a4ba7`, og utløseren er ukjent.
- **Konsekvens:**
  - Bytte fra sett 1 (5 knokler) til sett 2 (6 knokler) kan gi lese/skriv utenfor lista.
  - Lista kan også beholde sett 1s knokler. Da treffer verdiene feil knokler.
  - **Dette gjelder også den installerte `ZZ_RCMusket_aim.wd`:** head=2 med 6 knokler mot ei liste som er fylt fra sett 1 (5 knokler).
  - Ingen krasj ble observert, men minnekorrupsjon kan ikke utelukkes.

### Trygg løsning ved konstruksjon (forslag, endrer planen i §26)
- Caven sjekker ved knokkel 0: `antall(ut) != [esp+0x20]`.
  - Hvis ja: tøm lista (`[esi+0x10] = [esi+0xc]`, trygt fordi postene er POD) og hopp til `0x7c2576`, løkkas egen utgang.
  - Neste frame fyller motoren lista på nytt fra riktig sett (`0x7c20f7`).
- Dette gjelder alle head-verdier, også når man går ut av pistoltilstanden.
- I vanilla er antallene alltid like:
  - `0x7bf0e0` gir sett 1 for head 0/1/>4.
  - Vanilla-filene bruker bare head 1, eller 0 for actions uten SCALLERS.
  - Lista fylles fra sett 1.
  - Grenen slår derfor aldri til i vanilla.
- Bivirkning: Når man går ut av pistoltilstanden, mister man én frame med uttoning (overgangen kan rykke).

### Anbefaling
- **Fjern `ZZ_RCMusket_aim.wd` fra Mods.** Den gir ingen synlig effekt, men kan utløse indeksering utenfor lista (se over).
  - Endringen er på 0 byte i exen og angres ved å legge fila tilbake.

## 28. Kandidat 2 for RC-armsikting (22.12) – bygget, ikke installert, ikke testet i spillet

### Flytting av `_aim`
- Jeg har ikke verktøy for å slette eller flytte filer på PC-en. Derfor ligger `Flytt_aim_ut_av_Mods.bat` (28d324ce…) i spillmappa.
- Skriptet flytter `WDFiles\Mods\ZZ_RCMusket_aim.wd` urørt til `RCMusket_backup\aim\ZZ_RCMusket_aim.wd`.
- Status: ikke kjørt ennå. Fila ligger fortsatt i Mods (sjekket).
- Ekstra kopi: `/mnt/user-data/outputs/aim_staging/ZZ_RCMusket_aim.wd` (96e0fbbd…).

### Funn under kontrollene (bevist, endret planen)
- **Sett 3 og 4 brukes av motoren til ben-IK** (`0x7c2606`–`0x7c2d7f`, aktivt når `[0xddd20c]`==2, eller ==1 og `[actionset+4]` != −1).
  - Benene i sett 3 og 4 legges til etter hode-settet i utlista (`0x7c2714`–`0x7c27b6`).
  - Sett 3 kan altså ikke brukes til «ned». **Ned-tabellen (RCs def 10) ligger i exe-caven.**
- Sett 2 brukes bare via `head` (`0x7bf0e0`) og i act-skriveren (`0x7c3290`, `0x7c3eff`).
- Motoren tømmer selv utlista når den er større enn settet, men bare uten IK (`0x7c259c`–`0x7c25f3`). Når lista er mindre enn settet, indekserer den utenfor lista (§27).

### Filer (`/home/claude/ab/aim2/out/`, kopi i `/mnt/user-data/outputs/aim2_staging/`)
- `TwoWorlds2_RCMusket_AIM.exe` `914a2e96545dbc9dcd8d13800663190df1d992b287959f386cb65cd9e2ccee6e`
  - fra installert exe 1bd07dee…
  - 377 endrede byte: krok `0x7c21ae` = `e9 4d be 74 00 90 90 90 90`, cave `0xf0e000` (364 B), ned-tabell `0xf0e1a0` (72 B)
- `ZZ_RCMusket_aim2.wd` `671f36b09784a8e8e159fe841f6025a3b57ca4629308004b3d6b9c861a5fffa2`
  - bare `ActionSets\HERO.act` a10577b6…
  - hashen på pakka endres ved hver bygging fordi tidsstemplet endres. Innholdet er det samme.
- `HERO.act.diff`, `cave.asm.txt`, `make_aim2.py` (bygger og kontrollerer alt på nytt)

### HERO.act-diff mot installert (`2a5e71a3`)
- def 2 erstattes av RCs def 5 (opp), alle tre akser, 6 knokler i rekkefølgen `Head`, `Spine1`, `Spine2`, `Spine3`, `RightShoulder`, `RightArm`.
- `head="2"` på de 6 `STATE_MOD_Pistol*`. Def 1, 3 og 4 og alle andre actions er byte-identiske.

### Cave
1. **Knokkel 0:** utlista må ha nøyaktig n poster (n = settets antall), eller med IK n + sett 3 + sett 4. Ellers tømmes den (`end=begin`, POD) og løkka forlates (`0x7c2576`). Motoren fyller den igjen neste frame (`0x7c20f7` → `0x7c2109`–`0x7c2188` + IK-tillegget).
2. **head ≠ 2:** originalinstruksjonene, så `0x7c21b7` (samme ZF for `je`).
3. **head == 2:**
   - `w = asin(cam.fwd.z [0xdd701c]) · 0.6369426` (`sqrt` klemmes ≥ 0)
   - `w ≥ 0` → sett 2 (RC opp), ellers → ned-tabellen (RC def 10)
   - `ut.xyz = w · sett.xyz`
   - lagrer pushad + xmm0–2, så `0x7c2561`. Krever at sett 2 har 6 knokler.

### Kontroller: 37/37 bestått
- 12 data-kontroller (HERO.act, bindpose, avgrensning, XML, pakke).
- 7 exe-kontroller:
  - original-byte på kroken og null i caven
  - diffen er bare krok, cave og tabell
  - `je` er beholdt
  - alle hoppmål er innenfor caven eller `0x7c21b7`/`0x7c2561`/`0x7c2576`
- 18 emuleringer av caven (unicorn, syntetiske strukturer):
  - head 0/1 går originalveien med riktig ZF og uten skriving
  - opp, ned, flatt og z=1 (ingen NaN)
  - knokkel 5 nedover = RCs `RightArm` def 10
  - feil antall gir ingen skriving
  - tømming og ingen tømming i alle kombinasjoner, med og uten IK (vanilla-steady-state 5 / 5+3+3 tømmes ikke; inn/ut av pistolen tømmes)
  - registre og xmm bevares

### Bevist av kontrollene
- Kroken og caven tråkker ikke på eksisterende kode.
- Vanilla-veien (head 0/1) er uendret og tømmer aldri lista i steady state, verken med eller uten IK.
- Opp/ned-valg, vekt og alle tre akser blir som designet.
- Byttet mellom sett 1 og sett 2 kan ikke lenger indeksere utenfor lista.
- Kameraets z-fortegn er bevist (§27).

### Trenger fortsatt én spilltest
- Om armen faktisk peker mot siktekorset: RCs verdier på TW2s skjelett og akserekkefølge, og om skalaen er passe (k = TW2-normalisering).
- At scaler-løkka kjøres for helten i pistoltilstandene hver frame. Antatt, ikke sporet til kallstedet.
- x87-stakken ved kroken. Caven bruker 2 plasser og rydder etter seg.
- Visuell rykk: ingen demping, og ved overgang ut av pistolen tømmes lista i én frame.
- Musketten, armbrøsten og vanlig hodebevegelse skal være uendret.
- `head="2"` i DLC/Update-`.act` er ikke sjekket. Grenen gjelder bare head == 2.

### 28b. Installert for én spilltest (22.12, kl. 14.02)
- `Flytt_aim_ut_av_Mods.bat` er kjørt.
  - `RCMusket_backup\aim\ZZ_RCMusket_aim.wd` 96e0fbbd… er urørt.
  - Mods inneholder ikke lenger `_aim`.
- Lagt inn:
  - `TwoWorlds2_RCMusket_AIM.exe` 914a2e96… i spillmappa
  - `WDFiles\Mods\ZZ_RCMusket_aim2.wd` 671f36b0…
  - Begge er sjekket på PC-en.
- Den vanlige `TwoWorlds2_RCMusket.exe` 1bd07dee… er uendret.
- **Tilbakerulling:** start den vanlige exen og fjern `ZZ_RCMusket_aim2.wd` fra Mods.

### 28c. Testresultat (22.12, kl. 14.10): ~1 FPS i sikting – alvorlig ytelsesregresjon

**Rancor:** spillet faller til ca. 1 FPS når helten går inn i siktestillingen med AIM-kandidaten.

**Tilbakerulling:**
- Start vanlig `TwoWorlds2_RCMusket.exe` **og** fjern `ZZ_RCMusket_aim2.wd` med `Rollback_aim2.bat` (2de4d34b…). Skriptet flytter den urørt til `RCMusket_backup\aim2\`.
- Den vanlige exen sammen med `aim2`-dataene (head=2, 6 knokler) gir samme risiko for indeksering utenfor lista som `_aim` (§27). Derfor må pakka ut.

**Funnet i kandidaten (bevist i koden):**
- Feil i IK-betingelsen i caven. Motoren bruker ben-IK når `[0xddd20c]==2` **eller** (`==1` **og** `[actionset+4] == −1`) (`0x7c257b`–`0x7c259a`: `je 0x7c2606`).
- Caven har den motsatte testen for flagg 1 (`cmp [edi+4],-1 / je lst_bad`).
- Med flagg 1 og `[actionset+4] == −1` regner caven lista med ben (n+6) som feil. Den tømmer den **hver frame**.
- I frames der lista er tom, går motorens IK-kode (`0x7c2857`– …) over ben-postene med grensesjekk.
  - Hver brudd kaller `_invalid_parameter` → TW2-handleren `0xa74740`: `sprintf` + rapport via `0xa74060`.
  - Det er sannsynligvis den tunge biten, og etterpå indekseres det utenfor lista.

**Ikke forklart:** Samme feil burde også slå til i idle (head 1), ikke bare i siktestillingen. Årsaken er derfor *sannsynlig, ikke bevist*.

**Andre undersøkte kandidater:**
- x87-stakken er balansert rundt løkka (`0x7c20ba`–`0x7c20ca`).
- `filelog.txt` fra testen viser ingen fil-flom.

**Konklusjon for design:** Tøm-og-bygg-opp-mekanismen er selv risikabel. Den kan gi tomme lister i frames der motorens IK-kode venter ben-poster.

**Forslag til ny design (ingen tømming):**
- Legg flintlåsens knokler (`Spine3`, `RightShoulder`, `RightArm`) til **sett 1** med verdi 0, etter TW2s 5 knokler.
- Sett 2 får **nøyaktig samme 8 knokler i samme rekkefølge**, med RC-verdiene.
- Da er utlista alltid bygget med 8 knokler (+ ben ved IK), uansett action. Antall og identitet er like for head 1 og head 2, og caven trenger ingen sjekk eller tømming av lista.
- Vanilla-effekt: 3 ekstra knokler med 0-rotasjon. At det er uten synlig effekt må bekreftes i spilltest.

## 29. Kandidat 3: fast knokkelliste (statisk ferdig 22.12, ikke installert)

**Filer:** `/home/claude/ab/aim3/out/`, kopi i `/mnt/user-data/outputs/aim3_staging/`.
- `TwoWorlds2_RCMusket_AIM3.exe` 676a73ee…
  - 305 B endret: krok `0x7c21ae` som i kandidat 2, cave `0xf0e000` (282 B), ned-tabell `0xf0e180` (8×3 floats)
- `ZZ_RCMusket_aim3.wd`, med `HERO.act` 42b29ff2…
- `HERO.act.diff`, `cave.asm.txt`, `make_aim3.py`

### Design
- **Sett 1** (alle vanlige hero-actions): TW2s 5 knokler uendret (`Neck`, `Head`, `Spine1`, `Spine2`, `Spine`), pluss `Spine3`, `RightShoulder`, `RightArm` med X=Y=Z=0.
- **Sett 2** (bare de 6 pistol-actionene, head=2): **samme 8 knokler i samme rekkefølge**, med RCs def 5 (opp, alle tre akser, 0 der RC ikke har knokkelen).
- **Ned:** RCs def 10 på de samme 8 radene, i exe-tabellen.
- Sett 3 og 4 (motorens ben-IK) er urørt.
- **Cave:**
  - head ≠ 2: originalinstruksjoner → `0x7c21b7`
  - head == 2: `w = asin(cam.z)·0.6369426`, så opp-settet eller ned-tabellen, `ut.xyz = w·xyz` → `0x7c2561`
  - Skriver bare hvis sett 2 har 8 knokler, `[esp+0x20]`=8 og indeksen er innenfor utlista.
  - **Ingen sjekk eller tømming av lista, og ingen tidlig utgang.**

### Kontroller 30/30
- Data:
  - sett 1 og sett 2 har samme 8 knokler i samme rekkefølge
  - sett 1 har TW2-verdier for de 5 knoklene og 0 for de 3 nye
  - sett 2 er RCs def 5
  - sett 3/4 er uendret
  - knoklene finnes i `bindpose.chm`
  - head=2 bare på de 6
  - 102 × head=1
  - andre actions er byte-identiske
  - XML er gyldig, og pakka leses tilbake identisk
- Exe:
  - originalbyte på kroken og null i caven
  - diffen er bare krok, cave og tabell
  - `je` er beholdt
  - hoppmålene er bare innenfor caven, `0x7c21b7` og `0x7c2561`
- Emulering:
  - head 0/1 går originalveien (ZF riktig, ingen skriving, listestørrelsen uendret)
  - head 2 opp/ned/flatt/z=1
  - ned for `Head`/`RightShoulder`/`RightArm` = RCs def 10 × w
  - feil antall → ingen skriving
  - indeks utenfor lista → ingen skriving
  - IK-liste 8+3+3: ben-postene og størrelsen er urørt

### Bevist statisk
1. **Like lister:** Sett 1 og sett 2 har like antall og navn i lik rekkefølge.
   - `0x7bf0e0` gir sett 1 for head 0/1 og sett 2 for head 2.
   - `[esp+0x20]` (`0x7c1c33`) er altså alltid 8 for heltens actions.
   - Lista bygges én gang (`0x7c20f7`) og trenger aldri bygges om ved bytte mellom head 1 og head 2.
2. **IK-løkka leser aldri forbi lista:**
   - Motoren legger til ben når lista har n poster (`0x7c270a`), og bruker etterpå n + sett 3 + sett 4 poster med samme antall (`0x7c2714`–`0x7c27b6`, `0x7c2857`– …).
   - Siden n er konstant 8, gjelder samme invariant som i vanilla (der n = 5).
   - Caven endrer aldri lista, verken størrelse, begin/end eller id-felt. Den skriver bare +0x18/+0x1c/+0x20 i poster med indeks < lengden.
3. **Nullrotasjon er nøytral (fra koden):** Forbrukeren `0x717360` matcher utposter mot knokler med id-feltet (`[post+0]`/`[post+4]`, `0x7175be`–`0x7175d5`), ikke med indeks.
   - Den sammenligner hver gruppe med standardverdier: skala (1,1,1,0) `+0x8`, rotasjon 0 `+0x18`, forskyvning 0 `+0x28`, med terskel `0xc81afc`.
   - Rotasjon 0 er altså motorens egen «ingen endring».
   - De nye knoklene i sett 1 lages av samme parser som TW2s egne (`0x7c2f40`/`0x7c30f0`/`0x7c0800`).
   - Originalformelen gir for dem `−p·0`/`y·0` = 0.

### Ikke bevist – trenger én kontrollert spilltest
- Rotårsaken til 1 FPS i kandidat 2 er ikke bevist. Sannsynlig årsak: den snudde IK-testen ga tømming i hver frame, og grensebruddene i ben-koden gikk til den tunge `_invalid_parameter`-handleren.
  - Kandidat 3 fjerner hele den mekanismen.
  - Hvis tregheten har en annen årsak, vil den vise seg igjen.
- At 0-rotasjon på 3 ekstra knokler er visuelt nøytral i idle, gange og musket-sikting. Hvordan `0x713620` legger på rotasjonen er ikke lest.
- At armen faktisk peker mot siktekorset, og om skalaen er passe.
- At scaler-løkka kjøres for helten i pistoltilstanden hver frame.
- DLC/Update-`.act` med head=2 er ikke sjekket.

### 29b. Installert for én kontrollert spilltest (22.12, kl. 14.23)
- `Rollback_aim2.bat` er kjørt.
  - `RCMusket_backup\aim2\ZZ_RCMusket_aim2.wd` 671f36b0… er urørt.
  - `aim2` er ute av Mods.
- Lagt inn og sjekket på PC-en:
  - `TwoWorlds2_RCMusket_AIM3.exe` 676a73ee…
  - `WDFiles\Mods\ZZ_RCMusket_aim3.wd` 51a5e16f…
- Uendret: vanlig `TwoWorlds2_RCMusket.exe` 1bd07dee…, `TwoWorlds2_RCMusket_AIM.exe` 914a2e96… (kandidat 2, brukes ikke) og `RCMusket_backup\aim`/`aim2`.
- **Tilbakerulling:** `Rollback_aim3.bat` (d2814d22…) flytter `aim3` urørt til `RCMusket_backup\aim3\`. Start deretter med den vanlige exen.

### 29c. Testresultat kandidat 3 (22.12, kl. 14.31)
- **Rancor:** heltens arm er «helt fucked up», også uten å sikte. Siktingen ser kanskje ut til å virke litt, men det er vanskelig å se.
- **Konklusjon:** Premisset om at 0-rotasjon er nøytral for de 3 ekstra knoklene i sett 1 (`Spine3`, `RightShoulder`, `RightArm`) er **motbevist i spillet**.
  - Bare å ha arm-knoklene i scaler-lista ødelegger armen i vanlige actions.
- Mulige forklaringer, ikke avgjort:
  1. Scaler-posten overstyrer knokkelens animasjonsrotasjon (absolutt) i stedet for å legge den til.
  2. Feltene skala (`+0x8`) eller forskyvning (`+0x28`) i nye poster har ikke nøytrale verdier.
  3. Rotasjonsrekkefølge eller akser på arm-knoklene.
- FPS er ikke rapportert som et problem i denne testen.
- **Tilbakerulling:** `Rollback_aim3.bat` + vanlig exe.
- **Tillegg (14.33):** Armen er «helt vridd», også uten sikting.
  - Det peker på at TW2 legger scaler-poster for arm-knokler på som noe annet enn «animasjon + 0». Det kan være relativt til bindpose eller i andre akser.
  - Det er ikke skala, for armen er ikke krympet. Koden som legger på rotasjonen (`0x713620`) er ikke lest.
- **Vurdering:**
  - Rygg- og hodeknoklene (`Neck`, `Head`, `Spine`, `Spine1`, `Spine2`) brukes allerede av TW2s egen hode-scaler i alle actions uten feil.
  - En design som bare bruker **disse 5 knoklene** gir:
    - samme liste i sett 1 og sett 2 (ingen ombygging)
    - ingen nye knokler
    - overkroppen bøyes opp og ned, og armen følger med
  - Arm-knoklene direkte krever reversering av `0x713620`.

## 30. Kandidat 4: sikting med overkroppen (22.12, installert kl. 15.05)
- **Skript:** `/home/claude/ab/aim4/make_aim4.py`, 32/32 kontroller.
- **Data:**
  - sett 1 = TW2 byte-identisk (5 knokler)
  - sett 2 = de samme 5 knoklene: `Spine`/`Spine1`/`Spine2` X = −30, resten 0
  - ned speilet med fortegnet på w
  - head=2 på de 6 pistol-actionene
- **Exe:** krok og cave som i kandidat 3, med sjekk for 5 knokler.
- **Installert og sjekket på PC-en:**
  - `TwoWorlds2_RCMusket_AIM4.exe` ec911132…
  - `WDFiles\Mods\ZZ_RCMusket_aim4.wd` 6608d167…
- `aim3` er flyttet urørt til `RCMusket_backup\aim3\`. Den vanlige exen er uendret.
- **Tilbakerulling:** `Rollback_aim4.bat` + vanlig exe.

### 30b. Testresultat kandidat 4 (22.12, kl. 15.07)
- **Rancor:** alt fungerer.
  - Ingen FPS-problem.
  - Musket, armbrøst og vanlig bevegelse er OK.
  - Ryggbøyen virker, men **roterer feil vei**. Ser man opp, bøyer overkroppen seg fremover og ned. Ser man ned, bøyer den seg bakover.
- **Bevist i spillet:**
  - Sett 2 med TW2s egne 5 knokler og caven gir ingen FPS-fall og ingen bivirkninger.
  - X er bøyeaksen for `Spine`/`Spine1`/`Spine2`, men med motsatt fortegn av hodet (`Neck`/`Head`).
- **Kandidat 5:** samme kode, `Spine`/`Spine1`/`Spine2` X = **+30**. Ned-tabellen følger automatisk. 32/32 kontroller.
  - `TwoWorlds2_RCMusket_AIM5.exe` f21f9a1e…
  - `ZZ_RCMusket_aim5.wd` e6315ca7…
  - Begge i `/mnt/user-data/outputs/aim5_staging/`.
  - Tilbakerulling: `Rollback_aim5.bat`.
- **Installert (15.41):** AIM5.exe f21f9a1e…, aim5.wd e6315ca7… sjekket på PC; aim4 urørt i RCMusket_backup\aim4\.

### 30c. Testresultat kandidat 5 (22.12, kl. 15.43)
- **Rancor (skjermbilde, sikter ned):** Overkroppen lener seg bakover og til siden i stedet for å bøye seg ned.
- **Rancors forklaring:** Pistolstillingen (RCs `PISTOL_IDLE`, side-stance) endrer ryggknoklenes egen rotasjon. Rotasjon om X blir derfor ikke «opp/ned» i denne stillingen.
  - For å få det til trengs en mer naturlig stilling: vanlig ståstilling med bare utstrakt arm, og så roteres ryggen.
- **Støttes av RC-dataene:** RCs egne sett for akkurat denne stillingen bruker X **og** Z på ryggen.
  - def 5: `Spine1` X −15, Z −17.3
  - def 10: `Spine3` X −7.23, Z −11; `Spine2` X −4.32, Z −5.72
  - Opp/ned-aksen i side-stance ligger altså omtrent midt mellom X og Z.
- **Mulige neste steg:**
  1. Bruke RCs X/Z-forhold på `Spine`/`Spine1`/`Spine2`. Billig: én bygging og én test.
  2. Bytte animasjon for siktestillingen til en naturlig stilling med utstrakt arm, og bøye ryggen om X. Krever en passende `.chm` (RC har ingen; TW2s magi-sikting er en kandidat).
- **Kandidat 6** (variant 1): `Spine`/`Spine1`/`Spine2` X −18, Z −24 (RCs X/Z-forhold for side-stance, ca. 30° per knokkel). Ned speilet. 32/32 kontroller.
  - `TwoWorlds2_RCMusket_AIM6.exe` 26f9873e…
  - `ZZ_RCMusket_aim6.wd` bac68416…
  - Begge i `/mnt/user-data/outputs/aim6_staging/`.
  - Tilbakerulling: `Rollback_aim6.bat`.
- **Installert (15.59):** AIM6.exe 26f9873e…, aim6.wd bac68416… sjekket; aim5 urørt i RCMusket_backup\aim5\.

### 30d. Testresultat kandidat 6 (22.12, kl. 16.00)
- **Rancor:** Siktingen virker perfekt.
- **Feil:** Når han går ut av siktemodus, blir torsoen stående litt rotert til siden.
- **Årsak (bevist i koden):** Motorens aktive gren for head 1 (`0x7c21ee`–`0x7c22d2`) skriver bare X (pitch) og Y (yaw). Uttoningen (head 0 / ingen blikkmål) toner X, Y og Z (`0x7c2388`/`0x7c246a`/`0x7c24c2`).
  - Z-verdien fra flintlåsen (−24·w) blir derfor stående når helten har aktivt blikkmål i head 1-actions.
  - I vanilla er Z alltid 0. Lista initialiseres til 0, og ingenting skriver Z.
- **Kandidat 7:** For head ≠ 2 ganges `ut[i].z` for gjeldende knokkel med 0.85 per kall (x87, balansert) før originalinstruksjonene.
  - I vanilla er dette en no-op (0·0.85 = 0).
  - ZF for `je` kommer fortsatt fra `cmp head,0`.
  - Grensesjekk mot utlista.
  - 34/34 kontroller.
  - `TwoWorlds2_RCMusket_AIM7.exe` a92aa087…
  - `ZZ_RCMusket_aim7.wd` d6fa7923…
  - Begge i `/mnt/user-data/outputs/aim7_staging/`.
  - Tilbakerulling: `Rollback_aim7.bat`.
- **Installert (16.38):** AIM7.exe a92aa087…, aim7.wd d6fa7923… sjekket; aim6 urørt i RCMusket_backup\aim6\.

### 30e. Kandidat 7: GODKJENT (22.12, kl. 16.39)
- **Rancor:** «funker helt perfekt». Siktingen opp/ned virker, og torsoen går tilbake etter siktemodus.
- **Backup:** `RCMusket_backup\flintlas_sikting_ok\`. Sjekksummene er verifisert på PC-en.
  - `TwoWorlds2_RCMusket_AIM7.exe` a92aa087…
  - `ZZ_RCMusket_aim7.wd` d6fa7923…
  - `ZZ_RCMusket.wd` 2bed4ae7…
  - `kilde.tgz` (byggeskript, diff, cave, denne dokumentasjonen)
  - `LESMEG.txt`
- **Opprydding:** `Slett_testfiler_sikting.bat` sletter `_AIM`/`_AIM3`–`_AIM6.exe`, `Rollback_aim2`–`6.bat`, `Flytt_aim_ut_av_Mods.bat`, `Slett_omdop.bat` og `RCMusket_backup\aim`…`aim6`.
  - Skriptet avbryter hvis backupen mangler.
- **Gjenstår:** Legge AIM7-patchen (krok + cave + tabell) og `HERO.act`-endringene inn i installer-oppskriftene (`twx/recipes/hero_sm.py` og exe-patchen). Bygge `ZZ_RCMusket.wd` med dem, så den egne `aim7`-pakken og AIM7-exen ikke trengs.

## 31. Kandidat 8: samme ryggbøy for musketten i sneak-sikting (22.12, kl. 16.45)
- **Ønske:** Musketten skal ha samme ryggrotasjon, men bare i sneak-siktemodus.
- **Avgrensning (bevist):**
  - Gjelder bare når actionen har head == 1 (TW2s `Fight7Tightened`-actions osv. har head=1), **og** utlista er heltens, **og** musket-sneak-aim-flagget `G_SA` (`0xe9d84a`) er satt.
  - Heltens utliste: `[[0xdd4b6c]+0x3fc]+0x140 == esi`. Kontrolleren er `unit+0x3fc` og sendes til `0x7a3b90` fra `0x53a04b` (helte-frame-kroken).
  - `G_SA` settes til 1 av musket-patchen når snik holdes med musket (`c6054ad8e90001` finnes én gang). Den nulles når helten forlater sikte-tilstandene (2 ganger).
- **Data:** uendret. `HERO.act` er byte-identisk med `aim7`, så `ZZ_RCMusket_aim7.wd` brukes videre.
- **Exe:** cave 411 B. Tabeller er flyttet til `+0x200` (flintlås ned), `+0x240` (musket), scratch/Z-faktor `+0x2ec`–`+0x2fc`.
  - Musket-tabell = flintlåsens verdier (`Spine`/`Spine1`/`Spine2` X −18, Z −24, Neck/Head 0). Brukes opp og ned, speilet av w.
- **42/42 kontroller.**
  - musket opp/ned
  - NPC med `G_SA`=1 → originalvei
  - helten uten `G_SA` (vanlig armbrøst-sikting/idle) → originalvei
  - head 0 → originalvei
  - feil antall eller indeks → ingen skriving
  - flintlåsen er uendret
- `TwoWorlds2_RCMusket_AIM8.exe` 27a62e1e… er installert i spillmappa. AIM7 og alt annet er uendret.
- **Tilbakerulling:** start `AIM7.exe`.

## 32. Kandidat 9: Musketakser beregnet fra benene i siktestillingen (22.12, kl. 16.55)
- **Test av AIM8:** Musketen roterte fra side til side. Flintlåsens X/Z-blanding passer ikke for Fight7-stillingen.
- **Metode:** Pitch-aksen er modellens X-akse (Y peker opp). Den regnes om til hvert ryggbens lokale akser i siktestillingen. Det gir `verdi = -30 · R_world(ben)^T · (1,0,0)`. Hvert ben ligger i `.chm`-treet, med lokal ROT som quaternion (x,y,z,w) eller som `SelfMatrix`, og `world = parent · local`.
  - Kontroll mot `PISTOL_IDLE` (flintlås): resultatet ble (−20…−22, ~0, −20…−24), som er de godkjente verdiene (−18, 0, −24).
- **Kilde:** `FIGHT7_TIGHTENED.chm` er hentet fra `DLC_PIRATES_PC.wd`, oppføring 4770. Den finnes ikke i `Graphics.wd`. Den ble lest ut med `RCMusket_backup\hent_anim\Hent_musket_animasjon.bat`, som bare leser.
- **Musket-tabell:** Neck/Head 0; `Spine1` (−29,2, −6,0, 3,4); `Spine2` (−29,2, −6,9, −1,4); `Spine` (−28,3, −5,4, 8,4).
- **Resten:** Alt annet er som i AIM8. 42/42 kontroller passerte, og dataene er identiske med `aim7`.
- **Resultat:** `TwoWorlds2_RCMusket_AIM9.exe` (9c8693f8…) er installert. Verktøy: `/home/claude/ab/aim9/chm.py` og `axes.py`.

## 33. Kandidat 10: riktig matrisekonvensjon og rask retur (22.12, kl. 17.00)
- **AIM9-test:** Rotasjonen var fortsatt feil, og kroppen gikk sakte tilbake etter siktet.
- **Feil 1: konvensjon.** `SelfMatrix` i `.chm` er en D3D-radvektormatrise, med translasjon i rad 3. Den må transponeres til kolonneform.
  - Bevis: skulderen er en quaternion i `PISTOL_IDLE` og en matrise i `FIGHT7`; fortegnet stemmer bare transponert.
  - Med transponering peker flintlåsarmen langs +Z (yaw −7°), og `Spine2` gir eksakt (−18,0, −0,7, −24,0).
  - I `FIGHT7` peker armbrøsten/musketten langs +Z (yaw 18°, pitch −3°).
  - Nye musketverdier: `Spine1` (−20,8, 2,4, 21,5); `Spine2` (−17,8, 6,6, 23,2); `Spine` (−23,7, −0,4, 18,4).
  - Z har motsatt fortegn av flintlåsen. AIM8 og AIM9 var derfor feil.
- **Feil 2: sakte retur.** Når helten ikke er i musket-sneak-aim, gikk ryggbena (indeks ≥ 2) tilbake bare gjennom TW2s trege fade.
  - Fiks: for heltens kontroller fades også X og Y med 0,85 per kall i head≠2-veien.
  - Hodet og NPC-er er som før. Den aktive formelen overskriver fortsatt X/Y når den kjører.
- **Resultat:** 45/45 kontroller. Dataene er identiske med `aim7`. `TwoWorlds2_RCMusket_AIM10.exe` (a7532ab6…) er installert.

## 34. AIM10 godkjent (22.12, kl. 17.32)
- **Status:** Rancor bekreftet «alt funker helt perfekt». Musket-sneak-aim, rask retur og flintlåsen fungerer.
- **Backup:** `RCMusket_backup\musket_sikting_ok\` inneholder `AIM10.exe` (a7532ab6…), `kilde.tgz` og `LESMEG.txt`. Hashene er verifisert på PC-en.
- **Datapakke:** `ZZ_RCMusket_aim7.wd`, med backup i `flintlas_sikting_ok`.
- **Opprydding:** `Slett_testfiler_musket.bat` i spillmappa sletter `AIM8.exe`, `AIM9.exe` og `RCMusket_backup\hent_anim\`. Den avbryter hvis backupen mangler.
- **Senere:** AIM10-patchen og `HERO.act` (def 2 + `head="2"`) skal inn i installer-oppskriftene.

## 35. Hurtigild: Multi Arrow erstattes med musket (22.12, kl. 17.45)
- **Ønske:** Når Multi Arrow aktiveres med musket, skal man kunne skyte uten å lade («klikk skyt, klikk skyt»). Varigheten øker med nivået, og det er en kort pause mellom skuddene.
- **Skill-id:** Multi Arrow = 46 (`0x2e`). Kilde: exe-ens skill-navnetabell `0xddf158` (8 byte per oppføring); MultiArrows ligger på indeks 46 og PoisonArrow på 49 (= `0x31`, Broadside), så tabellen stemmer.
- **Patch** `/home/claude/ab/rf/make_rf.py`, oppå AIM10:
  - **RF**, `0xf0f000`: kallet til MAIM på `0xe992a3` går hit først. Med musket i slot 0 fjernes Multi Arrow-valget (`+0x202 == 0x2e`).
    - Er ferdigheten ikke på nedkjøling, starter hurtigild.
    - Varighet: nivå 1 = 5 s, nivå 10 = 15 s (lineært). Nivået hentes med `0x4b2fe0(46)`.
    - Nedkjøling: 30 s, og skill-baren viser den gjennom ordet `+0x1032+0x2e*2`.
  - **RFLD**, `0xf0f180`: erstatter MAIMs «ladd?»-`cmp` på `0xe9ed8f`.
    - I skuddtilstand 854 noteres tiden.
    - Utenfor den settes trekkverdien til 1,0 når 250 ms har gått, så neste klikk skyter.
    - Et klikk innenfor pausen forkastes, så det ikke blir lading.
    - Kallet slutter med den originale `cmp`.
- **Kontroll:** 20/20 i emulering. `TwoWorlds2_RCMusket_RF1.exe` (2374bbe5…) er installert.
- **Uavklart:** Om TW2 trekker ammo ved ladingen (Tighten) eller ved skuddet. Hvis det skjer ved ladingen, er hurtigild-skuddene gratis.

## 36. Hurtigild RF2 (22.12, kl. 17.55)
- **RF1-test:**
  - Ingen kuler kom ut.
  - Det virket som det varte «vannvittig lenge».
  - Det må også virke uten sneak.
- **Årsaker:**
  - TW2s egen skuddtilstand avfyrer ikke når trekkverdien bare tvinges til 1,0, fordi armbrøsten trenger noe fra Tighten.
  - Trekkverdien sto igjen på 1,0 etter at tiden var ute, så musketten virket «ladd for alltid».
- **RF2:**
  - **Skudd:** Ved første bilde i skuddtilstand 854 kaller RFLD selv `CHero::Fire` (vtable `+0x1e8`, slik flintlåsen gjør) med trekkverdi 1,0. Deretter slippes røyk-referansen (`0x424c40(0)` på `+0x34c`) og trekkverdien settes til 0. Ett kall per skudd (`G_SHOT`).
  - **Utløp:** RF sjekker utløpet hvert bilde. Da slås hurtigild og klikk-siktet av, og musketten lades ut (`slot+0x70 = 0`).
  - **Uten sneak:**
    - Kommando-kroken tar angrepsklikket også mens hurtigild kjører; hjelperen på `0xe9fc38` tester `G_SNKIN | G_ON`.
    - Et klikk uten sneak slår på et «klikk-sikte» (`G_VSN`) som MAIM regner som holdt sneak; hjelperen på `0xe9ed7b` tester `G_SNKIN | G_VSN`.
    - Klikk-siktet varer 1,5 s etter siste klikk/skudd. Da går helten tilbake til idle via `res2` 0,125, som før.
- **Kontroll:** 31/31 i emulering.
- **Resultat:** `TwoWorlds2_RCMusket_RF2.exe` (7800128e…) er installert. RF1 ligger igjen og kan slettes.

## 37. Hurtigild RF3 (22.12, kl. 17.58)
- **RF2-test:** Det fungerer, men siktekorset vises ikke i klikk-siktet uten sneak.
- **Endring:** Siktekors-sjekken XCHK (`0xe99600`) testet bare `G_SNKIN`. Den testen kaller nå samme hjelper som MAIM, `G_SNKIN | G_VSN`.
  - Zoomen (SNIPC) er uendret, så klikk-siktet har ingen zoom.
- **Kontroll:** 32/32.
- **Resultat:** `TwoWorlds2_RCMusket_RF3.exe` (a380eb9d…) er installert.

## 38. Powder Keg: navn og ikon (22.12, kl. 18.05)
- **Ønske:** Skillen skal hete Powder Keg og bruke tønneikonet fra RC, laget på samme måte som Broadside-ikonet.
- **Ikon:** RC `DIALOGS.dds`, cellen (140,0)–(210,70), med tre tønner. Det er gjort om til samme gullpreg som Broadside: `small.powderkeg_icon`.
- **Ikonfiler:** TW2s `Skill_MultiArrows.prt` i variantene Small, Small_Inactive, Small_ActiveInactive og Dialog. Teksturen byttes på samme måte, med Multi Arrows egne ruter:
  - Small (102,153,152,203)/512
  - Hero (400,0,448,48)/512
  - Dialog (0,0,0,25,0,25)
  - Oppskrift: `small.powderkeg_prt` / `powderkeg_textures`, der `skill_prt` har fått valgfrie `jobs`/`hero`. Broadside gir samme resultat som før.
- **Navn:** `SKILL_NAMES['SkillMultiArrows'] = 'Multi Arrow / Powder Keg'`, samme mønster som Broadside. Beskrivelsen er uendret.
- **Exe RF4 = RF3 + omdirigeringer:**
  - Omdirigeringstabellen (`0xe9e200`) har andre data rett etter slutten. Derfor kopieres den til `0xf0f700` sammen med fire nye oppføringer: `Skill_MultiArrows.prt` → `Particles\MOD\Skills\{v}\Skill_PowderKeg.prt`.
  - `mov esi, 0xe9e200` på `0xe9e00b` er eneste referanse, og den peker nå på kopien.
  - Emulert omdirigering: de fire nye, Broadside og kartet går riktig. Small_Active og andre stier er uendret.
- **Kontroll:** Exe 36/36, pakke 5/5. Uten det nye navnet er språkfila byte-identisk med den installerte.
- **Installert:**
  - `TwoWorlds2_RCMusket_RF4.exe` (e9a2ff56…)
  - `WDFiles\Mods\ZZ_RCMusket_powderkeg.wd` (12feb8bd…)
  - Tilbakerulling: `Rollback_powderkeg.bat`
- **Senere til installeren:** `build.py` må legge Powder Keg-prt/teksturer i rot-wd-en.

## 39. Powder Keg-ikonet med Multi Arrow over (22.12, kl. 18.45)
- **Ønske:** Multi Arrow-ikonet skal stå som et lite ikon over tønnene, siden skillen bruker begge.
- **Endring:** `small.powderkeg_icon(rc_dialogs_dds, tw2_hero_skills_hd)`.
  - Tønnene står nede til venstre (370 px av 512).
  - TW2s eget Multi Arrow-ikon (tre piler) står oppe til høyre (240 px). Det er hentet fra `DLGHERO_SKILLS_HD.DDS` i `Update20.wd` (52621a30…), cellen (400,0)–(448,48)/512.
  - Pilene er gjort tykkere med `grey_dilation` 9, ellers forsvinner de i skill-bar-størrelse.
  - Rundt pilene er det et mellomrom i tønnene, og alt har gullpreg som Broadside.
- **Pakke:** `ZZ_RCMusket_powderkeg.wd` (f38e0eae…), 5/5.
- **Exe:** uendret (RF4).
- **Installer:** `sources.json` må få `tw2.hero_skills_hd` (Update20) til ikonet.

## 40. Powder Keg godkjent, backup tatt. Neste: brannbombe/isbombe (22.12, kl. 18.50)
- **Backup:** `RCMusket_backup\powderkeg_ok\` inneholder `RF4.exe` (e9a2ff56…), `ZZ_RCMusket_powderkeg.wd` (f38e0eae…), `kilde.tgz` og `LESMEG.txt`. Hashene er verifisert på PC-en.
- **Ønske:**
  - Fire Arrow (47) og Frozen Arrow (48) med musket gir et kast av brannbombe eller isbombe mot siktekorset med en gang skillen trykkes.
  - Skaleringen skal være som for pilene.
  - Ikoner: RCs flaske med flamme (Rancors skjermbilde) for brann. En redigert kopi med iskrystall i midten for is.
- **Funnet i RC:**
  - Kast-animasjoner i HERO.act: `STATE_Throw_Stone` (`MOCAP\RAVENSCRY\THROW\THROW_STONE.chm`), crouch-variant og kniv-kast.
  - `HUMAN_BOMB.act` i `startup.wd`.
  - I exe: `GrenadeBounceSpeedMul`, `AMMO_BOMB`.
- **Ikonkilde:** Flaskeikonet finnes ikke i de lokale RC-utdragene (DIALOGS/HUD/HUD2). `RCMusket_backup\hent_rc\Hent_RC_ikoner.bat` bare leser: den lister RC `graphics.wd` og kopierer ut grensesnitt-teksturene.

## 41. Bomber, steg 1: elementskudd med en gang (22.12, kl. 18.55)
- **Rancors svar:** lite område; nedkjøling som is/brann i dag; gratis.
- **Statisk funn:**
  - Valgt skill ligger på `hero+0x202`.
  - Etter et skudd regner fyringsfunksjonen (`0x51d6b0`, ved `0x51db3f`/`0x51db83`) skill-kostnaden (`0x5d5e50`) med valget og kaller `vcall +0x1f4(skill, verdi)`, trolig for nedkjøling/forbruk.
  - Broadside-notatet sier at musketten ellers ville skutt et giftskudd med Poison Arrow valgt. Musketskudd ser altså ut til å kunne ta elementeffekten.
- **Steg 1 (RF5):** Velges Fire Arrow (`0x2f`) eller Frozen Arrow (`0x30`) mens musketten er trukket (`hero+0xf8` bit 4), kaller BOMB (`0xf0f800`) `CHero::Fire` med en gang med valget intakt, trekkverdi 1,0 og røyk-ref sluppet. Trekkverdien settes tilbake etterpå.
  - Står valget fortsatt etter skuddet, fjernes det. Med musketten i sliren skjer ingenting.
  - Kontroll: 41/41.
  - `TwoWorlds2_RCMusket_RF5.exe` (4ef558a9…) er installert.
- **Testen skal vise:**
  - om skuddet går ut fra idle,
  - om brann- og is-effekten kommer på,
  - om spillet selv starter nedkjølingen,
  - om det trekkes Lead Shot.
- **Senere steg:** kasteanimasjon (RC `THROW_STONE`), bombemodell, bue, område. Ikonene venter på `Hent_RC_ikoner.bat`.

## 42. RF6 + skills-pakke: nedkjøling og bombeikoner (22.12, kl. 19.05)
- **RF5-test:**
  - Skuddet går med en gang og har brann/frost, men er en muskettkule.
  - Det kan spammes. Skillen blir grå, men nedkjølingen stopper ikke bruk.
  - Ingen ammo trekkes (TW2 har ikke musket-ammo).
- **Nedkjøling (RF6):** BOMB sjekker spillets eget nedkjølingsord (`hero+0x1032+id*2`, det samme som skill-baren viser). Er det ≠ 0, fjernes valget uten skudd. 46/46.
- **Ikonkilde funnet:**
  - `Hent_RC_ikoner.bat` listet RC `graphics.wd` (`rc_graphics_liste.txt`) og kopierte ut grensesnitt-teksturene.
  - Flaska er cellen (770,0)–(840,70) i samme RC `DIALOGS.dds` som Broadside/Powder Keg (3b2ac649…), synlig i `_TMP_DIALOGS`.
- **RC har også (til senere steg):**
  - granatmodell `Models\EQ\WEAPONS\GRENADE_01\WP_GRENADE_01_1.vdf` (+ `_2`, `.mtr`, `WP_GRENADE_01.dds`)
  - eksplosjon `Particles\Weapons\expl_grenade.prt`
  - kast-animasjoner i HERO.act
- **Ikoner:** `small.bomb_icons` lager brann (flaska som den er) og is (flammen fylt, iskrystall med seks armer skåret ut i midten), begge i gullpreg via `_gold`.
  - Prt-filer fra TW2s `Skill_FireArrow`/`Skill_FrozenArrow`.
  - Ruter: hero (150,0,198,48) / (250,0,298,48); dialog (384,128,512,256) / (0,256,128,384).
  - Teksturnavn `RC_FIREBOMB01`/`_02`/`_03`, `RC_ICE_BOMB01`/`_02`/`_03`.
- **Navn:** «Fire Arrow / Fire Bomb» og «Ice Arrow / Ice Bomb». Spillet kaller Frozen Arrow «Ice Arrow».
- **Exe:** 8 nye omdirigeringer (strenger på `0xf0fa00`). Tabellen har 17 oppføringer på `0xf0f700`. Emulert: alle riktige.
- **Pakke:** `ZZ_RCMusket_skills.wd` (3f369f83…) samler Powder Keg og bombene med én `GAME_DATA.lan`. Den erstatter `ZZ_RCMusket_powderkeg.wd`.
  - `Klargjor_bomber.bat` flytter den gamle pakken til backup.
  - Tilbakerulling: `Rollback_bomber.bat`.
- **Installert:** `TwoWorlds2_RCMusket_RF6.exe` (6635a1cd…).

## 43. RF6 godkjent på ikon og nedkjøling. Analyse av ekte bombekast (22.12, kl. 19.15)
- **Test:** Ikonene og nedkjølingen virker, men det er fortsatt et kuleskudd med brann/frost og ingen bombe.
- **Missilvalg:**
  - Fyringsfunksjonen (`0x51d6b0`) lager missilet med `0x7a8870(slot0-våpen, …)`.
  - Malen hentes av `0x7a7e10`: våpenparametre `+0x9e` (innebygd missil). Er den 0, brukes kogger-slot 8, ammo-param `+0x59`. Begge er objekt-id-er; oppslag via `0x425790`.
  - Plan: under bombeskuddet settes våpenets `+0x9e` midlertidig til et eget bombemissil.
- **Missilfelter i par** (sammenlignet: `MIS_STONE`, `MIS_KNIFE`, `MIS_ARROW_35`, `MIS_TRAP_BOMB_01/08`, `MIS_TRAP_ICE`, `MIS_FIREBALL`):
  - 2 = modell/prt
  - 4 = lydsett
  - 22 = fart (pil 540, stein 600, ildkule 150)
  - 18 = flagg (pil 7744/1088, feller/ildkule 64)
  - 34 = treff-effekter (feller: `EXP_TRAP_BOMB_01`/`08`/`02`; ildkule `FIRE_FIRE_D_MISSILE_HIT`)
  - 10–13 = skadeandeler?
  - 20/27/28 = ukjent (feller 40/10000/50, ildkule 40/250/50)
  - `MIS_TRAP_BOMB_*` og `MIS_TRAP_ICE` er TW2s egne eksplosive feller. Det er et mulig grunnlag for området.
- **RC-filer:** granat `WP_GRENADE_01` (vdf/mtr/dds), `expl_grenade.prt`, `THROW_STONE`/`THROW_CROUCH_STONE.chm` (helkropp, opp-maske; HSA_SHOOT ved bilde 16–20 av 40).
  - Utlesingen skjer med `RCMusket_backup\hent_rc\Hent_RC_granat.bat`, som bare leser byte-områder (offsets fra `rc_graphics.head.bin`).

## 44. Bomber, steg 2a: granat i bue med eksplosjon (22.12, kl. 19.30)
- **RC-filer utlest** (sha256 av utpakket): `WP_GRENADE_01_1.vdf` b1892aed…, `WP_GRENADE_01.dds` 31984b67… (DXT1 256²), `THROW_STONE.chm` f23c6c33…, `THROW_CROUCH_STONE.chm` 610eee5f…, `expl_grenade.prt` aca2ed9c…
- **Tyngdekraft (bevist):**
  - `0x7b3530`/`0x7b3ad0` lager `CPhysicsProjectileGravity` (`0x7b9390`) når missilparam `+0x11` har bit `0x400` (par-felt 18). Ellers lages `CPhysicsProjectileSimple`.
  - Bolt/pil har 7744 = `0x1e40` (gravitasjon). Felt 22 = fart, felt 27 = tyngde i % (musketkula 3500/5 = flat, bolt 600/100).
- **Par:** `par.make` legger `MIS_ARROW_35-MIS_BOMB_FIRE` og `…_ICE` til sist, så alle tidligere 63 objekter er like etter navneoppslag.
  - Klonet fra PotFF-bolten, med modell `MOD_MI_GRENADE_01.vdf`, fart 700, tyngde 100 og flagg `|0x400`.
  - Treff-effekt på alle underlag: `EXP_TRAP_BOMB_01` (brannfelle) / `EXP_TRAP_BOMB_02` (isfelle). Det er TW2s egne effektobjekter med `TT\EXPL\EXP_BOMB_01.prt` og `SND_TRAP_BOMB_01`, men uten skade.
  - Røykspor (felt 33) følger skadetypen (cold/fire …) av seg selv.
- **Modell:** `models.grenade`: PotFF-pilens vdf med RC-granatens mesh (samme 36-byte format, sentrert) og `TexS0 WP_GRENADE_01.dds`. `meshparams` har fått `MOD_MI_GRENADE_01.vdf`.
- **Exe RF7:** BOMB finner bombemissilets id ved navn i objekttabellen (`[0xd71100]`, 0x13-byte oppføringer, navn på `[e]+0xd`, slik flintlåskula gjør) og cacher den.
  - Våpenparam `+0x9e` (eget missil, leses av `0x7a7e10`) settes midlertidig til id-en under `CHero::Fire` og tilbakestilles etterpå.
  - Finnes ikke missilet, blir det vanlig elementkule. 50/50.
- **Pakke:** `ZZ_RCMusket_skills.wd` (47f412e4…) har i tillegg `Parameters\ZZ_RCMusket.par`, `MeshParams-RCMusket.dat`, granatmodellen og teksturen. Den overstyrer filene med samme sti i `ZZ_RCMusket.wd`.
- **Installert:** `TwoWorlds2_RCMusket_RF7.exe` (7d664d64…).

## 45. Bombekast droppet, RF6 godkjent (22.12, kl. 19.15)
- **Rancor:** «likte forrige build bedre. skyter umiddelbart brann eller frost skudd. dette blir mer plunder en det er verdt». Kast-animasjonen ble ikke spilt i RF7 (den var heller ikke laget ennå).
- **Gjeldende versjon:** RF6. Fire/Ice Arrow med musket gir et elementskudd med en gang. Spillets egen nedkjøling og skalering. Ikoner og navn «Fire Arrow / Fire Bomb» og «Ice Arrow / Ice Bomb».
- **Tilbakeført:**
  - Bombemissilene i `par.py`, `models.grenade` og granatlinja i `small.meshparams` er fjernet. Par- og meshparams-oppskriftene er igjen byte-like de installerte.
  - `ZZ_RCMusket_skills.wd` er bygd på nytt uten par/modell (22 filer) og installert (cdbdfd39…).
- **Backup:** `RCMusket_backup\bomber_ok\`: `RF6.exe` (6635a1cd…), `ZZ_RCMusket_skills.wd`, `kilde.tgz`, `LESMEG.txt`. Hashene er verifisert på PC-en.
- **Opprydding:** `Slett_testfiler_bomber.bat` sletter RF1–5 og RF7 og de gamle bat-filene, flytter `ZZ_RCMusket_powderkeg.wd` ut av Mods til `powderkeg_ok` og sletter `RCMusket_backup\hent_rc` (utlest RC-materiale). Den avbryter hvis backupen mangler.
- **Til senere (installer):** RF6-patchen og skills-pakken skal inn i oppskriftene. Kildene trenger da `Update20` `DLGHERO_SKILLS_HD.DDS` (Powder Keg-ikonet).
- **Kunnskap tatt vare på:** gravitasjonsflagget `0x400` (par-felt 18), felt 22/27, missilvalg `+0x9e`/`0x7a7e10` og RC-granat- og kastfiler (se § 43–44).

## 46. RF8: skuddanimasjon for Fire/Ice-skillen også utenfor sikte (22.12, kl. 19.25)
- **Ønske:** Avfyringsanimasjonen spilles bare i siktemodus. Den skal tvinges, også uten sikte eller ladd våpen.
- **Løsning:** Klikk-siktet fra rapid fire gjenbrukes.
  - **Trykk:** BOMB legger skillen i kø (`G_BPEND = 0x2f/0x30`, tid `G_BT`), slår på klikk-sikte (`G_VSN`), legger inn et klikk (`G_CLICK`) og setter musketten ladd (1,0). Valget fjernes.
    - MAIM tar da helten gjennom TD7 til SH7 via `res2` 0,375 → 0,41, som ved sneak-sikting.
  - **Skudd:** RFLD går først til BLD hvis noe står i kø.
    - I 854 (skuddanimasjonen starter) setter BFIRE skillvalget tilbake og kaller `CHero::Fire` med trekk 1,0. Deretter slippes røyk-ref, musketten lades ut, køen tømmes og valget fjernes.
    - Utenfor 854 holdes musketten ladd.
  - **VK** (fra RF når rapid fire ikke går):
    - Kommer animasjonen aldri (1,2 s), fyres det likevel.
    - Klikk-siktet holdes i live mens noe står i kø eller skuddet spilles, og slutter 1,5 s etter. Helten går da til idle som før.
- **Plassering:** BLD `0xf0fe00`, BFIRE `0xf0fe80`, VK `0xf0ff00`. Variabler `V+0x30`/`0x34`. Kontroll: 52/52.
- **Installert:** `TwoWorlds2_RCMusket_RF8.exe` (7ea6dc41…). Datapakken er uendret.

## 47. RF9: siktekors alltid med musket, sikte kuttes etter skill-skudd (22.12, kl. 19.30)
- **Ønske:** Siktekorset skal alltid vises med musket. Etter Fire/Ice-skuddet stod helten ca. 1 s i siktestilling; den skal kuttes rett etter skuddanimasjonen.
- **Siktekors:** I XCHK (`0xe99600`) erstattes sneak-testen etter `G_MUSK`-testen med `test esp,esp` + 5 nop (ZF=0). Korset vises dermed når musketten er trukket (`G_MUSK`); Dueling Pistols/flintlås er som før.
- **Kutt etter skudd:** BFIRE setter `G_BSHOT` (`V+0x31`). VK: når `G_BSHOT` er satt og tilstanden ikke lenger er 854, slås klikk-siktet av med en gang og flagget nulles. Helten går da til idle via `res2` 0,125.
  - Uten skill-skudd gjelder fortsatt 1,5 s (rapid fire).
- **Kontroll:** 56/56.
- **Installert:** `TwoWorlds2_RCMusket_RF9.exe` (2de12d47…).

## 48. RF10: Distraction Arrow som skill-skudd (22.12, kl. 19.35)
- **Ønske:** Distraction Arrow skal fyres med en gang skillen trykkes, som Fire/Ice; det å måtte trekke armbrøsten først føltes klønete.
- **Endring:** RF sender valget `0x32` (DistractionArrow, indeks 50 i skill-tabellen `0xddf158`) til BOMB-køen, i tillegg til `0x2f`/`0x30`. `0x2e` (Powder Keg) og `0x31` (Broadside) går som før.
  - BFIRE fjerner nå valget uten vilkår etter skuddet.
- **Kontroll:** 59/59.
- **Installert:** `TwoWorlds2_RCMusket_RF10.exe` (201d3d8e…).
- **Avgrensning:** Gjelder bare musketten. Med bue/armbrøst er Distraction Arrow som før.

## 49. RF11: full kraft på Powder Keg- og skill-skudd (22.12, kl. 23.40)
- **RF10-test:** Distraction virker, men Powder Keg-kulene gir ingen skade.
  - Rancors tips: skaden regnes ut fra opptrekket.
- **Årsak:** Dette er allerede kjent fra Broadside (§ Broadside i `patch_flintlock.py`): skuddkraften er heltens bue-opptrekk (0 uten Tighten), med mindre våpenmalens flagg `+0xc` har bit 2 (full kraft).
  - Trekkverdi 1,0 på slot `+0x70` alene er ikke nok.
- **Endring:** RFLD (Powder Keg) og BFIRE (Fire/Ice/Distraction) setter bit 2 i `[[slot+0x10]+0xc]` under `CHero::Fire` og tilbakestiller etterpå (push/pop), som Broadside gjør.
- **Kontroll:** 59/59; testene sjekker at flagget er satt under skuddet og tilbakestilt etterpå.
- **Installert:** `TwoWorlds2_RCMusket_RF11.exe` (e7691bf9…).

## 50. RF11 gir fortsatt ingen skade. Diagnose med shotdump (22.12, kl. 23.45)
- **Statisk funn:**
  - `CHero::Fire` (`0x652a00`) er bare `0x51d6b0` (basefyring) + `0x6527b0` (rekyl/kamera), altså samme vei som Broadside.
  - Forskjeller fra Broadside: den kaller `0x51d6b0` med `G_DFIRE` = 1, får flintlåskula `MIS_BULLET_02` (MISLOOK) og NPC-sikte (NOTGT), og skadefeltene 56/57 (`+0x83`/`+0x85`) ganges med G_BSDX.
- **Diagnose:** `TwoWorlds2_RCMusket_RF11D.exe` (f5d52ff1…) = RF11 der kallet på `0x51da66` går gjennom SHOTD.
  - Skuddloggen finnes allerede i patchen. Den skriver én post på 0x4a0 byte per missil til `RCMusket\shotdump.bin`: argumenter, våpen, mal, `G_SLOT`/`G_DFIRE` og det nye missilobjektet.
  - Den gamle `shotdump.bin` (21.12) er tatt vare på lokalt i `ab/rf/diag/shotdump_2112.bin`.

## 51. Shotdump 22.12: årsaken til 0 skade. RF12 (22.12, kl. 23.55)
- **Logg:** 4 poster (`ab/rf/diag/shotdump_2212.bin`): vanlig skudd, Powder Keg ×2, Ice.
  - Argumentene til `0x7a8870` er like (skytter, 0, 100, spredning 0).
  - Mal `+0xc`: vanlig `0x1a8e0000`, våre `…0002` (full kraft satt).
  - **Missilet:** `+0x108` = `0x1c000000` og `+0x10c` = `0x0f` ved vanlig skudd, **0 ved våre**. Dette er skaden: angrepsstrukturen på missil `+0xe4`, `+0x24`/`+0x28`.
  - `+0x138`: 0x20 mot 0x16. `+0x70`: 0x1100 mot 0.
- **Hvor skaden regnes:** I missil-init `0x7b7ae0` kaller `0x5d5a10(eier, missil+0xe4, …, våpen+0x1d, våpenparam)` skriptfunksjon nr. 13 i RPGCompute (tabell `[0xddd1f4]`, funksjon `+0xd0`).
  - Skriptet gir 0 for skudd uten Tighten. Trolig mangler ammoen («ladd» skjer i Tighten-hotspoten), men skriptet er ikke lest.
- **Broadside og Dueling Pistols gir skade.** De fyrer med `G_DFIRE` = 1 (`0xe99510`): flintlåskula `MIS_BULLET_02` (MISLOOK) og sikte uten låst mål (NOTGT, siktekorset).
- **RF12:** RFLD (Powder Keg) og BFIRE (Fire/Ice/Distraction) setter `G_DFIRE` = 1 rundt `CHero::Fire`, i tillegg til full kraft.
  - HLP er flyttet til `0xf0ffc0`, fordi RFLD vokste til 195 B.
  - Kontroll: 59/59.
- **Installert:**
  - `RF12.exe` (bac830bd…)
  - `RF12D.exe` (9e5259e6…), samme som RF12, men med shotdump

## 52. RF12 gir heller ingen skade. Heltedump (23.00)
- **Shotdump 22.12 viser:** Våpenmalen er lik ved vanlig skudd og våre skudd: `+0x83`/`+0x85` = 2200/2200, type 5, rekyl 10, `+0x9e` = 0 (missilet kommer fra kogger-ammo), trekk 1,0.
  - Forskjellen ligger derfor utenfor våpenet. Skriptet (RPGCompute nr. 13) får eieren (helten) og missilet, og må lese noe hos helten som bare Tighten setter.
- **RF12E** (4041dc53…) = RF12 + kroken `0xf10000` på `0x51da66`: skriver `[0xdd4b6c]` (helten) 0x1000 byte til `RCMusket\herodump.bin` per skudd, og går så til SHOTD (`shotdump.bin`).
  - Sammenligning av vanlig skudd mot våre skal vise feltet som er 0 hos oss.

## 53. Heltedump 23.12: skuddet var ikke «klargjort». RF13 (23.12, kl. 00.05)
- **Logg (`ab/rf/diag/herodump_2312.bin` + `shotdump_2312.bin`):** 1 vanlig skudd (skade `0x1c000000`/`0xf`) og 3 egne skudd (0).
  - Helten ved vanlig skudd mot våre:
    - `+0xf4`: `0x500001` / `0x500000` (bit 0)
    - word `+0x1fc`: 10000 / 0 (`+0x1fe` = 10000 i begge)
    - `+0x9ec`: 0 / 1
    - `+0xc5c`/`c60`/`c64`: 0 / satt
- **Kilde (bevist):** `0x51d3d0` (eneste kaller er `0x52d256`, Tighten-hotspoten) er spillets «klargjør skudd».
  - Avbryter hvis `+0xf4` bit 0 allerede er satt. Ellers sjekker den kan-fyre (`0x7a89d0`) og regner angrepsverdier (`0x5d6840`).
  - Setter `+0x1fe` (maks) og `+0x1fc` (opptrekk), `+0x200`/`+0x204`/`+0x206` og `+0xf4 |= 5`, og musket-feltene `+0x330`/`+0x32c`/`+0x35c` fra mal `+0x95`/`+0x96`/`+0x97`.
  - Uten den gir skriptet 0 skade.
- **RF13 = RF11 + `mov ecx, esi; call 0x51d3d0`** rett før `CHero::Fire` i RFLD (Powder Keg) og BFIRE (Fire/Ice/Distraction).
  - Ingen `G_DFIRE` (RF12 er forkastet), så musketkula og siktet beholdes. HLP ligger på `0xf0ffc0`.
  - Kontroll: 59/59, med stub som teller kallet.
- **Installert:**
  - `RF13.exe` (de3269cb…)
  - `RF13E.exe` (88aed44d…), samme som RF13, men med hero- og shotdump

## 54. RF13: Powder Keg gir skade. Fire/Ice-logg, RF14 med fullt opptrekk (23.12, kl. 00.10)
- **Test RF13:** Powder Keg virker. Fire og Ice så ut til å skade flere ganger per kule.
- **Logg (`ab/rf/diag/shotdump_2312b.bin`, `herodump_2312b.bin`):** ett Ice- og ett Fire-skudd gir nøyaktig 2 poster, altså ett missil per skudd og ingen dobbeltskudd.
  - De gjentatte treffene er derfor brann-/frosteffekten (skade over tid), som før bare var synlig fordi kula ga 0.
  - Missilskaden var 0x078e mot 0x0f1c ved fullt ladd vanlig skudd, altså nøyaktig halvparten: klargjøringen setter `+0x1fc` = 5000 av `+0x1fe` = 10000 (start-opptrekk).
- **RF14:** Etter `0x51d3d0` settes word `+0x1fc` = `+0x1fe` (fullt opptrekk) i RFLD og BFIRE. Skuddene får dermed samme skade som et fullt ladd skudd. Kontroll: 59/59.
- **Installert:** `TwoWorlds2_RCMusket_RF14.exe` (7d710961…).

## 55. RF14 godkjent: skillene som med bue (23.12, kl. 00.15)
- **Funn:** Spillets beskrivelser viser at element-skillene regnes av fysisk skade.
  - Fire Arrow: «additional %d%% of your Physical Damage as Fire Damage with an explosive range».
  - Ice Arrow: tilsvarende, med frost og nedkjøling i et område.
  - Distraction: eksploderer med % av fysisk skade som åndeskade.
  - Uten kuleskade blir de derfor 0. De tre skadekildene (kule, element-eksplosjon i område, effekt over tid) er hvordan skillene virker med bue.
- **Rancor:** «det er det jeg ønsker» (som med bue). RF14 beholdes.
- **Backup:** `RCMusket_backup\skuddskill_ok\` inneholder `RF14.exe` (7d710961…), `ZZ_RCMusket_skills.wd` (cdbdfd39…, samme som installert), `kilde.tgz` (skript og loggene 23.12) og `LESMEG.txt`. Hashene er verifisert på PC-en.
- **Opprydding:** `Slett_testfiler_skudd.bat` sletter AIM10, RF6, RF8–RF13 og D/E-variantene. Den avbryter hvis backupen mangler, og sletter seg selv til slutt.
- **Til installer senere:** RF14-patchen (RF-kjeden oppå AIM10) og skills-pakken skal inn i oppskriftene.

## 56. Slow-mo ved kritisk treff: første funn (23.12, kl. 00.25)
- **Rancor:** En fiende som angrep ham utløste slow-mo, trolig ved et kritisk treff, og den varte ca. 2 s. Han vil bruke effekten til kritiske treff med musket.
- **Funn:**
  - Rammetiden regnes i `0x4e3b50` (QPC): `dt = Δ/frekvens`, avgrenset og så ganget med `[0xd71818]` (konsollvariabelen «cam.global», start 1,0, registrert ved `0xc38ad1`).
    - Den leses også på `0x4e35ec`/`0x4dfb73`. Ingen kode skriver den, bortsett fra konsollen.
    - Den kan derfor brukes til egen slow-mo (sett f.eks. 0,3, og tilbake til 1,0 etter 2 s reell tid).
  - «Engine.NSTimeScale» (`0xdc1470`) brukes bare på `0xb2f223`/`0xb2f24a` (fysikk).
  - Ingen strenger i exe eller data for slow/slowmo/bullettime.
  - TW2s egen slow-mo ved kritisk treff er derfor ennå ikke funnet; den settes ikke gjennom «cam.global».
  - Musketens kritiske treff velges av spillet ved treffet: `HITCRITICAL_MUSKET_*`-effektene (par felt 34), med lyden `SND_MUSKET_CRIT`.

## 57. RF15 – slow motion på kritisk muskett-treff (23.12)

- Bygget av `ab/rf/make_rf15.py` = RF14 + slow-mo. Exe `TwoWorlds2_RCMusket_RF15.exe` 7b444253c34073dd… (70/70 tester).
- Signal for kritisk treff: oppslaget i arkivet (0xa7b3d0 → REDIR) går nå via CRITCHK 0xf10200. Hvis stien starter med `particles\mod\rc\crit\` (uavhengig av store/små bokstaver), settes G_CRIT 0xf10340. Disse partiklene brukes bare av HITCRITICAL_MUSKET_* (kritisk treff fra muskett/pistol).
- SMUP 0xf10280 kalles i hver helte-frame fra RF. G_CRIT + muskett trukket → `[0xd71818]` (cam.global, ganges med frame-dt i 0x4e3b50) = 0.3 i 2000 ms sanntid (GetTickCount), deretter 1.0. G_SMON 0xf10341, G_SMEND 0xf10344.
- Antagelse som ikke er testet: at partikkelfilen slås opp på nytt ved hvert kritiske treff (filelog viste 9 åpninger), og ikke bare caches etter første gang.
- Rollback: kjør RF14 (uendret).
- Test 23.12 (RF15): skudd med 5000 skade, ingen slow-mo. Filloggen viser at `Particles\MOD\RC\CRIT\Blood-Critical*.prt` slås opp ved hvert kritiske treff, så signalet finnes.
- Mistanke: `[0xd71818]` virker på kamera og bildetakt, men ikke på spilltiden. Den ganges inn i kamerafunksjonene (ecx=0xdd84xx) og i bildebegrenseren (0x4e3f7e–0x4e408d: venter til skalert dt ≥ min).
- RF15D (SMDIAG=1, 86c8c6f9…): slow-mo på hvert muskettskudd (prefiks `particles\mod\rc\`, som også treffer musket_shot.prt). Skriver markører til filelog via FLMARK 0xe9eb00 ("#### SM: …"). SMUP er flyttet til 0xf10400.
- RF15D krasjet under lasting. Årsak: den tredje markørteksten (0xf103e0, 0x30 byte med null-utfylling) overskrev de første 16 bytene av SMUP på 0xf10400. Emuleringen brukte koden direkte og ikke bytene i exe-fila, så feilen ble ikke fanget.
- Fiks: SMUP flyttet til 0xf10480. Testene kjører nå koden fra exe-bytene, og det er lagt til en kontroll av at markørene slutter før koden. Ny RF15D 66274d19… (74/74), RF15 3be75bff… (71/71).
- RF15D, andre test: ingenting gikk sakte. Rancor strøk funksjonen 23.12 ("ikke kritisk funksjon"). RF14 er fortsatt godkjent versjon. `Slett_testfiler_slowmo.bat` sletter RF15/RF15D. Sporet videre hvis det tas opp igjen: `[0xd71818]` styrer ikke spilltiden. Spillets egen crit-slow-mo må finnes via FIGHT_CAM_CRITICAL-avspillingen.

## 58. Installeren oppdatert til gjeldende build (23.12, commit 417f2e4)

- Exe: `ab/release/make_release.py` (også i `tools/exe_chain/`) = RF14 med to endringer: logg-kallet i REDIR (0xe9e078) er byttet ut med nop, og testkoblingen `Levels\Map_7_D03.lnd` → RC-øya er fjernet fra tabellen på 0xf0f700. 12/12 tester, inkludert emulering av REDIR. Release-exe 40b1e162…; `data/exe_patch.bin` er laget av TwoWorlds2_DX10.exe (c49ca138…), 109 endrede områder.
- HERO.act: `hero_sm.flintlock_aim` gjør det samme som aim7-tekstendringen. Gir samme fil som installert ZZ_RCMusket_aim7.wd (82a24f91…).
- Skills: build.py lager Powder Keg-, FireBomb- og IceBomb-prt-er og -teksturer, og GAME_DATA.lan har 4 navn. Nye kilder: tw2.skill_multi/fire/frozen.<4 størrelser> og tw2.hero_skills_hd (DLGHERO_SKILLS_HD.DDS, 52621a30…). sources.json har nå 84 kilder.
- Kontroll (`tests/run_build.py`): 77/77 filer i mod-wd-en er byte-like med installert ZZ_RCMusket.wd + _aim7 + _skills. Exe-en er lik release-exe-en. Lydfilene er uendret fra v0.1.0. Ogg-dekoderen avviker med ±1 i sampleverdi mellom PC og byggemaskin, og asncdat varierer for hver bygging.
- GitHub Actions run 51210588733 er OK (artefakt TW2-ExpandedWorld-Installer). Ingen release-tag, fordi taggen gir 403 herfra.
- `Slett_gamle_filer.bat` ligger i spillmappa. Den kjører bare hvis installert TwoWorlds2_RCMusket.exe = 40b1e162…, og sletter da RF14-exe, aim7/skills-wd, diagnosefiler og gamle backupmapper. Den beholder skuddskill_ok, backup_21_12_foer_kart.zip og øya.
- RC-øya er ikke med i installeren (Rancors valg). Release-exe-en leder ikke Map_7_D03 til øya. Til øya-testing må RF14 fra skuddskill_ok brukes.
