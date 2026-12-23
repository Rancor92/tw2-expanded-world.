# RC-skonnert i TW2 – fase 2b: statisk analyse (23.12.2026)

Ingen filer er hentet ut eller endret. Alt er lest fra det som allerede lå i arbeidsområdet:
- `tw2.exe` c49ca138… (disassembly `diag/tw2_ins.pkl`)
- TW2 `x/all_Physx` (300 `.phs`, 3 523 `.phx`)
- RC `x_physic`, `x_startup`, `x_update0`
- fire lokale PotFF-sektorer

Merking som i fase 1: **BEVIST** / **ANTATT** / **UKJENT**, med kilde.

**To adskilte løp (Rancors presisering):**
- **Løp A – styrbar båt:** TW2s `EQ_BOAT_01.phs`-format, med RC-bokser og -kapsler regnet om etter dokumenterte akser og transformasjoner.
- **Løp B – statiske eller gangbare skipsdeler:** §0-meshkoking.

Dette dokumentet handler om løp A. Løp B er uendret fra fase 1.

Skriptene ligger i `tools/rc_ship/2b/` (`phs.py`, `phxprim.py`, `axistest.py`, `aabbtest.py`, `fn.py`).

---

## 1. TW2 `.phs`-format (løp A) – dokumentert

**Kilde:** byte-lesing av `EQ_BOAT_01.phs` (1 973 B) og `PHX_CRATE_01.phs` (393 B). Leseren er testet på alle TW2-filer med samme hode (`tools/rc_ship/2b/phs.py`).

### 1.1 Hode (enkelt-aktør, versjon 2.5)
| Offset | Type | Verdi (båt) | Betydning | Status |
|---|---|---|---|---|
| 0x00 | f32 | 2.5 | formatversjon (andre filer: 2.0, 1.9, 2.1, 2.3) | BEVIST verdi, ANTATT betydning |
| 0x04, 0x08 | i32 | 1, 1 | antall aktører? | ANTATT |
| 0x0c | i32 + tekst | 5, `Actor` | navn | BEVIST |
| 0x15 | i32 | 1 | – | UKJENT |
| 0x19 | 8 B | `13 b1 61 58 70 7d f2 e3` | samme i båt og kasse (id/hash) | BEVIST lik |
| 0x21 | 3×f32 | 0,0,0 | aktørposisjon | ANTATT |
| 0x2d | 9×f32 | identitet | aktørrotasjon | ANTATT |
| 0x51 | i32 | 1 | body | BEVIST (prosedyren §13) |
| **0x55** | f32 | **250.0** (kasse: 9.0) | **masse** | BEVIST (§13: «masse × skala» hentes herfra) |
| 0x59 | u8 | 0 (2 av 84 filer: 65) | flagg | UKJENT. Kopieres |
| 0x5a / 0x5e | f32 | 1.0 / 1.0 (kasse 3.0 / 3.0) | sleepLin / sleepAng | BEVIST (§13) |
| 0x62 / 0x66 | f32 | 0.1 / 0.1 (kasse 0.3 / 0.3) | demping lineær / vinkel | BEVIST (§13) |
| 0x6a | i32 | 8 (kasse 4) | solver-iterasjoner | BEVIST (§13) |
| 0x6e, 0x6f | u8, u8 | 0, 0 | flagg (ett av dem slår av tyngdekraften, §13) | delvis UKJENT. Kopieres |
| **0x70** | i32 | **19** (kasse: 1) | **antall former** | BEVIST (stemmer med postene) |

### 1.2 Formpost (fra 0x74, rett etter hverandre)
| Felt | Type | Merknad |
|---|---|---|
| type | i32 | **0 = boks, 1 = kule, 2 = kapsel** (142/53/18 former i 112 filer) |
| pos | 3×f32 | i aktørens akser (z opp) |
| rot | 9×f32 | 3×3 rader |
| – | f32 | alltid 1.0 |
| – | i32 | alltid 0 |
| – | i32 | 0 i 146 former. 21/16/7/19 i noen andre filer (UKJENT, kanskje flagg) |
| gruppe/materiale | i32 | båt 3, kasse 1 (fordeling 1:97, 3:29, 2:7, 0:6, 6:5) |
| – | f32 | alltid −1.0 |
| – | i32 | alltid 0 |
| mål | boks 3×f32 halvmål · kapsel f32 radius + f32 høyde · kule f32 radius |

- **BEVIST:** 112 av 125 v2.5-filer med én aktør leses uten avvik. De 13 andre har et annet hode (ragdoll eller flere aktører) og er ikke relevante.
- Etter siste form kommer en trailer med **flytepunkter**. Se §8.3 (BEVIST).
- **Båtens 19 former, BEVIST:** 17 bokser + 1 kapsel (mast, r 0.99, h 60.08, ved z 29.5) + 1 boks (ror, ved y −36). Største skrogboks har halvmål 7.86 × 1.07 × 28.84. Båten er ≈ 85 enheter lang fra baug til akter, med baugen mot +y.
- **Kapselhøyde:** **ANTATT** at h er sylinderhøyden mellom halvkulesentrene (PhysX 2.8-konvensjon). Mastens topp ≈ 29.5 + 30 + 1 ≈ 60.5.

## 2. Akseprøven (løp A)
### 2.1 RC- og TW2-primitiver har samme lagringsform – BEVIST
- TW2s `2_ALTAR_05.phx` og RCs skipsfiler bruker samme beholder (magi `9f9966f6`).
- Begge har formnoder med Type 2 og barnenode `0xffffff04` (SelfMatrix, ParentMatrix, TMin/TMax) og samme verdityper: Type/SelfID 18, Name 22, TMin/TMax 20, matriser 21.
- RC har i tillegg `BVCMaterial` (18), og RC-kapsler har `DestParams` (20).

### 2.2 Plassering i tegne-aksene – BEVIST
- Lokal = SelfMatrix · ParentMatrix⁻¹. Bokshalvmål = barnets TMax.
- Den ytre TMin/TMax er AABB-en i tegne-aksene. Kontroll:
  - TW2-alteret: 6 bokser, avvik ≤ 0.07.
  - RC-master (kapsler): avvik ≤ 3e-6.
  - RC-skrog: 28 bokser. Maks avvik 2.6 på bokser som er 40–130 lange. ANTATT: de lagrede AABB-ene er litt unøyaktige; vi bruker barnedataene.
- **RC-kapsler har skalaen i matrisen,** med enhetskube ±0.5 (advarselen i §7). Radius = Sx/2 og sylinderhøyde = Sy, langs lokal y. **BEVIST:** MAST_01_A gir r 4.41, h 112.35, og regnet AABB treffer den lagrede innen 3e-6.
- **RC-skrogbokser har ren rotasjon** (skala 1, ortonormal). BEVIST for alle 28.

### 2.3 Tegne-akser → `.phs`-akser – BEVIST på ett objekt, ANTATT generelt
- Regel: **pos_phs = A(pos_tegn)** og **rot_phs = R_tegn · A**, der A(x,y,z) = (−x, z, y). Det er samme regel som for meshkokingen.
- **Rotasjonen:** alle 213 former i TW2s `.phs` med identitetsorientering har rot = A. BEVIST.
- **Posisjon og mål:** 27 TW2-objekter har både `.phs` og `.phx`. Bare 3 kan sammenlignes direkte, fordi resten har annet hode eller er laget for ulike deler av objektet:
  - `5_DUN_ADDONS_01_9`: AABB med A avviker 0.40, uten A 21.95 (objektet er 44 bred). **Regelen bekreftet.**
  - Lampe og kokong: `.phs` og `.phx` dekker ulike deler (hengende del mot hele), så de kan ikke brukes som bevis.
- **Begrensning:** `.phs` og `.phx` er laget hver for seg av TW2-utviklerne, så det finnes ingen eksakt fasit. Fasiten for løp A blir derfor: (1) regelen over, (2) RC-skrogets synlige mesh når det hentes ut i fase 2a, kontrollert som i fase 1 §6.4.

## 3. CBoat – de tre ukjente
### 3.1 Helteposisjon på båten
- **BEVIST:**
  - `CUnit::SetBoat` `0x528760`: `hero+0x140` = båt (referansetelt). Karakterkontrollerens kollisjonsgruppe byttes til 0x12 på båt og 0xf av båt (`0xa02c50`).
  - Den heves av `CHero` vt+0x19c `0x6356e0`, som ved avstigning lagrer `_LAST_BOAT_POS_` = sektor + båtens posisjon (`[båt+0x58..0x60]`).
  - Påstigning `0x52c810`/`0x52c930`: sjekker klasseflagg `0x1010412`, kaller `SetBoat`, setter båtens fører (`CBoat+0x17c`, `0x7aa9c0`), og **kopierer båtens 4×4-verdensmatrise (`båt+0x28`) inn i heltens** (`0x539500`, 16 dword). Ved annen sektor flyttes helten først med vt+0x118.
- **Konsekvens:** helten plasseres i **båtmodellens origo** med båtens orientering.
- **ANTATT:** heltens egen båtanimasjon ("OnBoat", `0x479ec7`) plasserer kroppen i forhold til origo, og helten kolliderer ikke med båtens former (gruppe 0x12).
- **Løst i §8.1:** helten følger båten hver frame med en fast forskyvning.
- **Krav til skonnerten:** origo må ligge der helten skal stå (ved rattet, på dekk). Se konflikten i 3.2.

### 3.2 Fremdrift og styring
- **BEVIST:** `CBoat` arver `CPassive`. Oppdateringen er `0x7ad510` → `0x7abd00` (1 257 instruksjoner), som bare kjører når en PhysX-aktør finnes (`båt+0x178`, fra fysikkobjektet `båt+0x9c`).
- **Kraftbasert:** alle kall på aktøren bruker `NxForceMode 5` (= akselerasjon, uavhengig av masse). Eksempler:
  - framover-kraft lokal y = `båt+0x1e4 · … · 0.008` (`0x7acb7f`)
  - dreiemoment fra `båt+0x330 · 40` (`0x7acbd6`)
  - vertikal demping −1.5 · vz (`0x7ad0a6`, vz fra hastigheten `0x7abdf5`)
- **Rorets punkt er hardkodet:** punkthastigheten leses i lokal **(0, −40, 0)** (`0x7ad14b`, `[0xd81cec]` = −40), altså 40 enheter akter for origo.
- **Alle båtkonstanter er globale og hardkodet:**
  - `0xd81cc8`–`0xd81d28` og `0xca436c`–`0xca4374`, bl.a. ±40, 1000, 20, 0.5, 0.15, 0.523599
  - Ingen av dem er per båtklasse.
  - `boat.sailarea 0.5`, `longvelmax 20` og `sailspeed 0.15` i `autoexecGame.con` har samme verdier som de statiske globalene (0.5 / 20 / 0.15). Navnene finnes **ikke** i exe-en, så linjene gjør ingenting. Bare `boat.AutoSailLiftVal` (`0xd81d28`) er registrert.
- **Konsekvens for størrelse (ANTATT, ut fra kraftmodus 5 og hardkodede konstanter):**
  - Fart og svingrate blir de samme uansett skrogstørrelse og masse.
  - Rorpunktet (−40) havner midtskips på en full skonnert (akter ≈ −175).
  - Kollisjon med land og grunner skalerer med skroget.
- **Flyting – løst i §8.2.** (Den opprinnelige teksten under står for sporbarhet.) Ingen kraft med posisjon ble funnet i selve båtkoden. Bare vertikal demping. Kandidater:
  - generell oppdrift for `CPassive` (kassene fløt i øya-testen, §13)
  - `ms.swim.BuoyancyMul` (`0xd84c00`) og `water.level` (`0xd803bc`)

  Ingen av dem har direkte lesere, så de leses via en peker. **Dette er det viktigste som gjenstår:** det avgjør om vannlinja følger masse og formvolum, eller origo.
- **Mulig konflikt (ANTATT):** hvis flytingen holder origo i vannlinja, mens helten plasseres i origo (3.1), vil helten stå i vannlinja inne i skroget på en stor skonnert. Den lille TW2-båten har dørk nesten i vannlinja. Mulige løsninger:
  - origo på dekk med riktig masse/volum, hvis oppdriften er formbasert
  - liten exe-endring som løfter helten
  - nedskalering

  Avgjøres når 3.2-flytingen er sporet.

### 3.3 Båtkamera – omfang
- **BEVIST:** kamerafunksjonen `0x4e3b50` velger båtparametere når et globalt tilstandsflagg er satt (`[0xdd5328]`, felt +0x28 i den globale tilstanden `0xdd5300`, kopiert inn i `0x442cd0`). Da leses globale konsollverdier: zoom maks = `interface.Camera.BoatZoomMax` `[0xd71758]` (`0x4e48e9`), pluss vinkler og avstander `0xd718f8`–`0xd7191c`.
- **Ingen data per båt eller båtklasse inngår.** Omfanget er **globalt: alle båter.**
- `interface.Camera.AddZOnBoat` (`0xd71788`) har ingen direkte leser. Den er enten ubrukt eller lest via en peker (UKJENT).
- **Konsekvens:** større kamera for skonnerten betyr enten (a) at alle båter får det (enkelt, via vår `.con`), eller (b) en liten exe-krok som velger verdier etter båtklasse ved `0x4e48e9`.

## 4. Riggnivåene (BEVIST fra `Ship_11_2.cfg`)
Hver part-linje er `part NAVN id forelder sokkel null A B C tx ty tz rx ry rz skala`. Feltene A, B og C er oppgraderingsnøkler. **BEVIST:** de stemmer med RC-kommandoene `ship.SetMastUpg`, `SetCannonCountUpg` og `SetGalionType`.
- **A = riggnivå 0/1/2.** Grunnsettet (0,0,0) = skrog, dekk, dekor og rigg nivå 1 (108 parts, mannskap medregnet). (1,0,0) = rigg nivå 2. (2,0,0) = rigg nivå 3. A 3–8 = galionsfigur 4–9.
- **B = antall kanoner:** 0 → 2, 1 → +4, 2 → +8. Kanontypen følger riggnivået: CANNON_01, 03 eller 05.

| Nivå | Master | Seil | Høyeste punkt (z) |
|---|---|---|---|
| 1 | MAST_01_A, MAST_02_A, MAST_02_B (+holder), 2× TOP_05 | 4: SQSAIL_01, SQSAIL_02, SAIL_01_A, SAIL_01 | ≈ 252 |
| 2 | + MAST_01_B, MAST_02_C | 7 | ≈ 283 |
| 3 | + MAST_01_C, 2× MAST_02_C | 11 | ≈ 339 |

Høyden er regnet fra part-z + kapselens topp × skala, ut fra RC-kollisjonen. TW2-båtens mast er ≈ 60.

**Skroget** (28 RC-bokser, regnet om, BEVIST mål): bredde 105, høyde fra kjøl til rekke 53, lengde **351** enheter. Måleenheten er den samme i begge spillene: tønner er ≈ 4 halvhøyde i begge (RC `BARREL_01`/TW2 `PHX_BARREL_02`). Støttes også av øya-importen.

**Forhold til TW2-båten:** lengde 351/85 ≈ 4.1×, bredde 105/24 ≈ 4.4×, mast (nivå 1) 252/60 ≈ 4.2×.

## 5. PotFF – båtplasseringer og farled
- **BEVIST:** ingen av de lokale PotFF-sektorene har en båtklasse i typelista:
  - `7_A01`: 168 typer, bare statiske `DLC_5_SHIP_03`-skip
  - `7_D01`: vrak og `BOAT_07`-dekor
  - `7_A01_1` og `12_a01` lot seg ikke lese med denne leseren
- **ANTATT:** båtene ligger i andre sektorer, eller lages av oppdragsskriptet (`EQ_BOAT_01_DLC` har objektreferanse 501 i felt 4).
- **UKJENT:** de konkrete plasseringene. Det krever innholdslista for PotFF-arkivet `DLC_PIRATES_PC.wd` (sektorene `7_B01`, `7_C01`, `7_A02`, `7_B02`, `7_C02`) og oppdragsfilene `Quests\TWII_DLC_SP1.qtx/.dat`. Ingenting av dette er hentet ut, slik du ba om.
- **Kartet, BEVIST** (`CAMPAIGN_CONFIG_1.txt`): PotFF-hovedøya er et rutenett på 3×2 sektorer (7_A01–7_C02), omgitt av `Sea`-ruter med egen havsektor `Map_SeaDLC1.lnd`. `KillHeroOnSea 0`, altså lov å være på havet.
- **Sektorstørrelse, ANTATT ≈ 5 120 enheter:** høydekartet er 512×512, og `MoveOutHero … 2560 2560` er midten.
- **Farled-vurdering:** en full skonnert (351) er ≈ 7 % av en sektorbredde. Det er greit på åpent hav rundt øyene. Kaier, viker og elveløp er laget for en båt på ≈ 85. **UKJENT** hvor TW2s båter ligger fortøyd, så det kan ikke måles før plasseringene er kjent.

## 6. Anbefaling (med evidens og avveininger)
**Rigg: nivå 1.**
- Færrest parts og seil (4).
- Lavest (≈ 252).
- Minst geometri.
- TW2-båten har én animert hovedseil-del (`SailMain`), og nivå 1 har ett tydelig hovedseil (SAIL_01_A).
- Nivå 2 og 3 kan legges til senere som egne klasser.

**Skala: bygg i 1.0, men avgjør endelig skala først når flytingen (3.2) er sporet.**
- **For 1.0:**
  - Autentisk.
  - Fart og styring er uavhengig av størrelse (kraftmodus 5).
  - `.phs`-primitivene skaleres med objektets skala (prosedyren §2: posisjon × skala, bokser × |skala|; ANTATT også for `.phs`-veien). Da kan 0.5 eller 0.6 testes ved å endre plasseringens skala, uten nye filer.
- **Mot 1.0:**
  - Rorpunktet (−40) havner midtskips.
  - Kaier og grunner.
  - Det globale båtkameraet er for nært.
  - Konflikten mellom heltens origo og vannlinja (3.2).
- **0.5 (175 lang, 2× TW2-båten):** passer bedre i TW2s farvann, men ser ut som en leke ved siden av helten (rekka i knehøyde).

**Testplassering: vår egen RC-sektor (`Map_RC_37_B02`, Dead Man's Treasure) på åpent hav.**
- Hvorfor:
  - Ingen vanlig PotFF-sektor endres.
  - Lnd-verktøyet for akkurat denne sektoren finnes og er bevist (`lndconv`, `objdiff`).
  - Det er hav rundt hele.
  - Kollisjonen mot øya er allerede godkjent.
- Ulempe: krever test-exe-en med koblingen 7_D03 → øya (RF14 i `skuddskill_ok`), ikke release-exe-en.
- Alternativ når PotFF-plasseringene er kjent: bytte klassen i én eksisterende båt.

## 7. Det som gjenstår før en spilltest kan foreslås
1. **Flyting (3.2):** spore lesere av `ms.swim.BuoyancyMul`/`water.level` via pekere, eller `CPassive`-oppdriften. Avgjør origo-plassering og masse.
2. **Hvordan helten følger båten hver frame (3.1).**
3. **Fase 2a (krever uthenting, først etter din godkjenning):** RC-skonnertens vdf/mtr (103 filer), TW2-båtens chv/chm, PotFF-sektorlista og oppdragsfilene. Deretter kontrollen mot synlig skrog (fase 1 §6.4).

**Kanoner** står fortsatt som framtidig grensesnitt (fase 1 §8). Kanonsoklene er nå kjent per nivå og antall (§4: B-feltet), men ingenting er implementert.


---

## 8. Oppfølging 23.12: heltefølge, flyting og skalering (statisk)

### 8.1 Helten følger båten hver frame – BEVIST
- **Kjeden:** `CBoat`-oppdateringen `0x7ad510` → hvis fører (`båt+0x17c`): `0x51c010` → `0x539900` (`CUnit::FollowCarrier`), hver frame.
- `0x539900` gjør dette:
  - Bærer = `unit+0x138` (hest) eller `unit+0x140` (båt).
  - Kopierer bærerens 4×4-matrise (`+0x28`, 16 dword).
  - For båt: legger til **forskyvningen −3 · X-akse + (−26) · Y-akse + 5 · Z-akse** (konstanter `[0xc80ef8]` = −3, `[0xc80efc]` = −26, `[0xc7fabc]` = 5, `0x5399c4`–`0x539a0c`).
  - Skriver heltens matrise (`+0x494…`), flytter karakterkontrolleren (`0x9fb020`) og setter matrisen via vt+0xb4 (eller vt+0x118 ved bytte av sektor).
- **Konsekvens:** helten står alltid **26 enheter akter, 5 opp og 3 til −x-siden av båtens origo**, i båtens akser (baugen er +y). For TW2-båten er det ved rorpinnen.
- Konstantene er globale og brukes også andre steder (`0x4342a9`, `0x4342b6`, `0x633c5a`). **De skal ikke endres** – det ville påvirke alle båter og mer til.
- **Origo ved rattet uten exe-endring (BEVIST at det er mulig, ANTATT at det ser riktig ut):** bygg skonnertmodellen og `.phs`-en slik at heltens ståplass ved rattet ligger i lokal **(−3, −26, +5)** fra origo. Origo blir da et punkt 26 enheter foran, 3 til siden og 5 under ståplassen. Ingen andre båter påvirkes.
- **Uavklart:** om båtens matrise på `+0x28` har objektskalaen i seg (da skaleres forskyvningen med objektskala). Se §8.4.

### 8.2 Flyting – BEVIST
- Flytingen ligger **ikke** i båtkoden. Den ligger i den generelle `CPassive`-funksjonen **`0x70d6c0`**, med kaller `0x70efb5`.
- Den bruker de registrerte innstillingene `buoy.timeoff` (`0xd803ac`, 1000), `buoy.torque` (`0xd803b0`, 50), `buoy.torque.limit` (`0xd803b4`, 0.2), `buoy.gravity` (`0xd803b8`, 98.1) og en løftekonstant `[0xd803a8]` = 0.2. Registrert ved `0xc46e81`–`0xc471c1`. `water.level` (`0xd803bc`, 25) har ingen direkte leser.
- **For hver aktør i objektet** (hopper over aktører som sover eller har flagg 0x80):
  1. Leser aktørens **flytepunkter**: en tabell på 52 byte per punkt i aktøromslaget `+0x88` (lengde/0x34, `0x70d7c2`). Ingen punkter = ingen flyting.
  2. Punkthøyde = punktets z + aktørens z (`0x70d819`). Vannhøyden i x,y kommer fra `0x56ef70`/`0x9fded0` (sektorvann, ellers en annen høyde).
  3. Hvis punktet er under vannet + 10: oppover-akselerasjon `buoy.gravity` 98.1 (kraftmodus 5, `0x70d973`). Den opphever tyngdekraften.
  4. Dybde d = (vann − punkt-z) · 0.5. Faktor = d · 0.1 hvis 0 ≤ d < 10, ellers 1. Løft = punktvekt(`+0x30`) · 0.2 · faktor oppover (kraftmodus 2 = hastighetsendring) når d > 0, ellers −0.2 · faktor (`0x70d99b`–`0x70da6b`).
  5. Med **nøyaktig 2 punkter:** stabiliserende dreiemoment begrenset av `buoy.torque.limit`, ut fra punktenes avstand fra origo (`0x70daa0`–`0x70e1e5`).
  6. For båter (klasseflagg `0x1010412`) brukes `0x7ab2b0` for vannstrømmen.
- **Konsekvens (ANTATT ut fra koden):** likevekten er der punktet ligger i vannflaten (d ≈ 0), og den er **uavhengig av masse og skrogvolum**, fordi kraftmodus 2 og 5 ikke avhenger av masse.
- **Vannlinja bestemmes altså av flytepunktenes z i forhold til origo.** Masse, skrogstørrelse og formenes volum påvirker den ikke.
- **For skonnerten:** origo ved rattet (§8.1) og flytepunkter med z = −(dekk over vannlinje). Da ligger skroget riktig i vannet. **Konflikten fra §3.2 er løst uten exe-endring** (ANTATT til flytepunktene er målt mot det synlige skroget).
- Massen påvirker bare støt og kontakt (og treghet via formene). Start med TW2-båtens 250, skalert etter volum, og juster bare hvis kollisjoner oppfører seg rart.

### 8.3 `.phs`-traileren (flytepunkter) – BEVIST
| Fra slutten av siste form | Innhold |
|---|---|
| +0x00 … +0x48 | fast blokk (lik i båt, kasse og tønne). Kopieres uendret |
| **+0x49** | i32 **antall flytepunkter** |
| +0x4d | per punkt 52 byte: **pos 3×f32, rot 3×3 f32, vekt f32** |
| slutt | 8 nullbyte |

- **BEVIST:** 75 v2.5-filer leses rent, og 64 slutter nøyaktig med 8 byte etter punktene. Fordeling: 33 filer har 2 punkter, 30 har 1, 12 har 0.
- **TW2-båten:**
  - 2 punkter: (−11.48, 0.34, **−4.27**) og (0, 34.91, **−4.27**), vekt 1.0, rotasjon = A.
  - Begge ligger på kjølens høyde (laveste skrogboks går til ≈ −4.06). Det andre ligger i baugen.
- **Kasse:** (−1.6, 0, 3.49) og (0, 1.46, 3.38).
- `tools/rc_ship/2b/phs.py` har `read()` og `buoy()`.

### 8.4 Skalering ved objekttransformasjon – delvis BEVIST
- Aktørbyggeren `0xa124c0` (samme kjede som `.phs`-veien, prosedyren §2) bruker objektskalaen (`+0x7c/+0x80/+0x84`):
  - **Posisjon** × skala og **masse** × sx·sy·sz (`0xa10850`)
  - **Boks:** halvmål × |skala|, med **omvendt komponentrekkefølge**: x·|sz|, y·|sy|, z·|sx| (`0xa12a1b`–`0xa12a66`). Skyldes aksebyttet; uten betydning ved lik skala.
  - **Kule:** radius × sx (`0xa12c54`)
  - **Kapsel:** radius × max(|sx|,|sy|), høyde × |sz| (`0xa12e5d`–`0xa12e98`)
  - **Mesh og konveks** (`0x9f97b0`/`0x9f9920`): uten skala (derfor `@S.SS` for mesh, §0)
- **Primitivene skaleres altså riktig ved lik objektskala.** Det trengs ikke nye mål i `.phs`. BEVIST.
- **UKJENT:**
  - om **flytepunktene** skaleres. `0x70cd10` returnerer bare tabellposten, og vi har ikke funnet hvor tabellen fylles.
  - om heltens forskyvning (§8.1) skaleres med objektet.
  - om rorpunktet (−40) gjør det. Det er en konstant og skaleres neppe.
- **Anbefaling:** bak skalaen inn i modell og `.phs` (én variant per skala) og plasser objektet med skala 1. Da er ingen av de ukjente avgjørende. Testskala 0.5 blir en egen klasse og fil, ikke en endret plassering.

## 9. Isolert implementeringsrekkefølge med statiske stoppkontroller
Ingenting her er gjort. Hvert steg er ferdig først når kontrollen er grønn.

| # | Steg | Statisk stoppkontroll |
|---|---|---|
| 0 | `.phs`-skriver: skriv TW2s `EQ_BOAT_01.phs` tilbake fra `phs.read` + `buoy` | **byte-lik rundtur** for båt, kasse og tønne (og alle 64 rene filer) |
| 1 | *(fase 2a, krever din godkjenning)* hent RC SHIP_01-filene (nivå 1) og TW2-båtens chv/chm | hasher logget. Kildene er uendret |
| 2 | Les skrogets synlige LOD-0, rattets plassering og dekkshøyden fra vdf-ene | RC-boksenes AABB (§2.2) ligger innenfor det synlige skroget ± margin |
| 3 | Velg ståplass ved rattet → origo = ståplass − (−3, −26, 5) | ståplassen ligger på dekk (dekket under, ingen form over hodet) |
| 4 | Bygg skonnertens `.phs`: RC-skrogets 28 bokser + mastekapsler (nivå 1) omregnet (A-regel, kapsel r = Sx/2, h = Sy), flyttet til nytt origo. Hode og trailer fra TW2-båten. Masse skalert. 2 flytepunkter på vannlinja (midtskips til siden og i baugen, som TW2-båten) | les tilbake: formtyper/antall stemmer, ingen seil/tau/flagg-former, alle former innenfor synlig skrog, flytepunktenes z = −(ståplass-høyde over vannlinje) + 5, rundtur byte-lik |
| 5 | Bak visuell modell: skrog + nivå-1-parts til én chv med beinene `Helm`/`SailMain`/`Flag`, samme origo. Skyggeleggere byttet (`fix_shaders`) | modellens AABB = formenes AABB ± margin. Ingen ukjente skyggeleggere. Punkter per bit under grensen |
| 6 | Ny par-klasse `EQ_BOAT_RC_SCHOONER` = kopi av `EQ_BOAT_01_DLC` med ny modell | diff mot originalklassen: bare modellfeltet endret. Klasseflagg `0x1010412` uendret |
| 7 | Én plassering i RC-øyas sektor på åpent hav (`objdiff`) | objdiff: én ny post, ingen andre endret. Posisjon i vann (dybde under kjølen > 0 fra høydekartet) |
| 8 | Filelog-kontroll i test-exe | loggen viser `EQ_BOAT_RC_SCHOONER.phs` og modellfila, ingen reserve |
| 9 | **Først nå:** forslag om spilltest (gå om bord, seil, kollisjon mot land) | – |

Kamera: ingen krok nå. Den globale `BoatZoomMax` vurderes etter steg 9.
Kanonfester: uendret som framtidig grensesnitt (cfg B-feltet, §4).


---

## 10. Steg 0 utført: `.phs`-skriver og rundtur (23.12)
Verktøy:
- `tools/rc_ship/phsfile.py`: `read`, `write` og `first_diff`. Hver byte i fila ligger i modellen, enten som tolket felt eller som navngitt råblokk.
- `tools/rc_ship/phs_roundtrip.py`: kontrollen.

Fullt resultat i `tools/rc_ship/phs_roundtrip_result.txt`. Ingen RC- eller PotFF-filer er brukt, og ingenting i spillet er endret.

**Resultat (BEVIST):**
| | Antall |
|---|---|
| TW2 `.phs` totalt | 300 |
| **Byte-lik rundtur** `write(read(f)) == f` | **84** |
| Skrevet, men ulik | **0** |
| Avvist av leseren: **ukjent format, ikke bestått** | 216 |

- **De 216 avviste er «ukjent format/avvist», ikke bestått.** Rundturen gjelder bare de 84 filene leseren støtter, og det er de som er relevante. 58 av de avviste har en annen versjon enn 2.5. Resten er ragdolls og fleraktørfiler (alle `MONSTERS/ANI_*`, `MOCAP/BINDPOSE_*`) eller filer med ledd (dører, porter, kjeder, skilt), der feltet etter hodet ikke er et formantall. Ingen av dem er relevante for båten.
- **`EQ_BOAT_01.phs`** (1 973 B, sha256 06c74cbb61c17daa): **byte-lik.** Alle felt er listet i resultatfila. Også `PHX_CRATE_01`, `PHX_CRATE_03` og `PHX_BARREL_02` er byte-like.
- **Redigeringstest:** båten med ny masse, én ekstra kapsel og ett ekstra flytepunkt skrives og leses tilbake med riktige verdier. Fila blir 2 109 B (= 1 973 + 84 + 52). **OK.**

**Felt som ikke er tolket (kopieres rått, men rundtrippes byte-likt):**
- `a`, `b`, `c` og `id` (8 B) i hodet. `flag_a`/`flag_b`/`flag_c`: (0,0,0) i 82 filer, (65,0,0) i 2.
- `trailer_fixed` (0x49 B): **samme innhold i 76 av 84 filer**, inkludert båten. 6 andre varianter.
- `tail`: 8 nullbyte i 70 filer. Lengre i 14 (ekstra data vi ikke bruker).
- **Skonnerten bruker båtens råblokker uendret.** Da er alle utolkede felt lik en fil spillet allerede godtar.

**Retting:** hodetabellen i §1.1 hadde feil offset etter massen. Det ligger én byte (0x59) mellom massen og sleepLin. Tabellen er rettet. Leseren i §1 ga likevel riktige former, fordi formantallet ligger på 0x70.

## 11. Skalering – to adskilte konklusjoner
1. **Primitive former (boks, kule, kapsel) og masse – BEVIST** (§8.4, `0xa124c0`/`0xa10850`): skaleres med objektskala. Ved lik skala trengs ikke nye mål i `.phs`.
2. **Flytepunktene – UKJENT** om de skaleres. Det samme gjelder heltens forskyvning (−3, −26, 5) og rorpunktet (−40).

**Bestemt for første fullskala-variant:** skonnerten plasseres med skala 1.0. **Flytepunktene regnes ut eksplisitt i fila** i fullskala-koordinater, i forhold til det valgte origoet ved rattet: z = −(ståplass over vannlinja) + 5, x/y som TW2-båtens mønster. De gjør altså ingen antakelse om skalering. En senere variant i annen skala får sin egen fil med punkter regnet ut på nytt for den skalaen.

## 12. Fase 2a – hva uttrekket krever fra Rancor
Ingenting av dette er startet. Det gjøres bare med din godkjenning. Metoden er den samme som `hent_rc`: jeg legger en `.bat` + `.ps1` i spillmappa, du kjører den, og den kopierer bare de nevnte bytene til en egen mappe. Spill- og arkivfiler endres ikke.

**Oppdatert 23.12:** én samlet kjøring i stedet for tre runder. Skript og manifest ligger til gjennomgang i `tools/rc_ship/fase2a/` (se README der). Det er ikke kjørt og ikke lagt i spillmappa.

**5.1-gjennomgang 23.12:** skriptet er sjekket statisk for Windows PowerShell 5.1: 0 kompatibilitetsfunn. Navn som bare skilte seg på store/små bokstaver er rettet, og stisjekkene er nå uten skille på store/små bokstaver. TOC-leseren gir samme resultat som Python på fem ekte v3/v4-arkiver, og 12/12 stand-in-tester består. Det som ikke kan verifiseres uten PC-en står i `tools/rc_ship/fase2a/README.md`.
- **Innhold:**
  - de 67 RC-oppføringene for riggnivå 1 (50 modeller + 17 materialer, uten skadevarianter og mannskap)
  - TW2-båtens `.chv/.chm/.mtr/.vdf` fra båtmappa, funnet ved navn i innholdsfortegnelsen til `Graphics.wd`, `Update11–13`, `Update20` og `DLC_PIRATES_PC`
  - innholdsfortegnelsene til alle de syv arkivene
- **Teksturer utsettes** til vdf/mtr-referansene er analysert.
- **Manifestet er sjekket mot config-referansene (BEVIST):**
  - 82 parts på nivå 1 (uten mannskap) gir 49 modellreferanser + skrogmodellen.
  - Alle 50 er i manifestet, og alle 50 `.vdf` i manifestet er config-referanser.
  - De 17 `.mtr` ligger i de refererte modellmappene.
  - Ingen av oppføringene er kryptert (flagg 1).
  - Lagret 7 869 894 B, utpakket 18 420 585 B.
  - Ingen av dem overstyres av RCs `update0.wd` (lokal utpakking).
- **Test med stand-in-arkiver (PowerShell 7.4): 12/12.** Testen kontrollerer at:
  - alle oppføringer er byte-like
  - ingenting er skrevet utenfor staging
  - skriptet nekter når staging finnes, når RC-størrelsen er feil, når RC-innholdsfortegnelsen er endret og når et TW2-arkiv mangler
- Skriptet er skrevet for Windows PowerShell 5.1, men bare kjørt i PowerShell 7 her (ANTATT kompatibelt).

- **PotFF-sektorene og oppdragsfilene trengs ikke** for første variant, siden teststedet er RC-øya. De hentes først når vi skal plassere skonnerten i PotFF.
- Etter hver runde: jeg sjekker hashene, og du kjører et slette-script for mellommappa når innholdet er overført.

**Ingen spilltest** før steg 2–8 i §9 har bestått de statiske kontrollene.

## 13. Fase 2a – faktisk uttrekk og statiske sjekker (23.12)

### 13.1 Faktisk omfang (godkjent: 79 filer, 0 avvik)
Kjørt én gang av Rancor 23.12 kl. 11:12 i Windows PowerShell 5.1, uten STOPP. Staging: `Two Worlds II\RCMusket_staging\skonnert_2a`. Kontroll: `tools/rc_ship/fase2a/verify_2a.py` → `verify_2a_result.txt`.

| Del | Planlagt | Faktisk | Hvorfor |
|---|---|---|---|
| RC-filer | 67 | 67 (50 vdf + 17 mtr) | Som manifestet. Offset, størrelse, flagg og nøkkel er like, og alle pakkes ut til riktig størrelse. |
| TW2-båtfiler | 3 (testen antok chv, chm og en EQ_BOAT_01.mtr i Update20) | 5 | Manifestet sier «alle .chv/.chm/.mtr/.vdf i `Models\EQ\BOAT_01\`». Graphics.wd har også `EQ_BOAT_01_FAKE.vdf` og `EQ_BOAT_01_FAKE.mtr`. DLC_PIRATES_PC.wd har sin egen `EQ_BOAT_01.chv`. **`EQ_BOAT_01.mtr` finnes ikke i noe arkiv.** Update20-antakelsen fantes bare i stand-in-testen. |
| Innholdsfortegnelser | 4 (stand-in-testen hadde bare 3 TW2-arkiver) | 7 | Én per arkiv som leses: RC graphics.wd + 6 TW2-arkiver. |

Ingen teksturer, ingen filer utenfor manifestet og ingen spillfiler endret. RC-TOC er lik hodet fra `hent_rc` (sha256 782047a9…).

### 13.2 RC-modellformatet (BEVIST statisk, `rc_format_2a.py` → `rc_format_2a_result.txt`)
- Alle 72 filene (67 RC + 5 TW2) har samme trefformat (magic `9F 99 66 F6`) som TW2. `twx.tree` leser og skriver dem tilbake **byte for byte**.
- 50 RC-vdf: 397 mesh-noder, 462 356 punkter.
- Punktformat (VertexFormat, byte per punkt):
  - RC: fmt 1/36 B (262 noder), fmt 1/52 B (7), fmt 2/44 B (12).
  - TW2-båten: fmt 1/52 B og fmt 2/60 B. Lightmap-shadere ser ut til å legge til 16 B (ANTATT ut fra 36→52 og 44→60).
  - **fmt 2/44 B tegnes ikke av TW2.** Dette er kjent fra øya: `assets.fix_shaders` gjør det om til fmt 1/36 B. Det gjelder 12 noder her.
- Shadere i RC-skipet: `metal` 176, `diffonly` 78, `lightmap_sss` 12, `diffonly_hs` 4, `Chrome_window` 4, `lightmap_hs` 3, `Chrome_glass` 2, `metal_alpha` 1, `lightmap` 1.
  - `Chrome_window` byttes allerede av `fix_shaders`.
  - Om TW2 har `lightmap_sss`, `Chrome_glass`, `diffonly(_hs)` og `metal_alpha`: **UKJENT**. TW2 tegner ukjent shader flatt og uten tekstur.
- Parametre bare i RC: BlendShape/BlendTangent, CShadow, ChildCount, First/LastFrame, GameName, LPos, LocLimX/Y/Z, PColor0–3, ParentMatrix, TexS3/TexS4. Bare i TW2-båten: BarrelBase, TMin/TMax. 32 er felles.
  - Hvordan TW2 håndterer de RC-egne: ANTATT ignorert. Det holdt for øya, men øyas modeller hadde ikke alle disse.
- Teksturer: 39 navn er referert. Noen er lånt fra bygninger (`BUILDING_GEN_WINDOWS_*`, `HOUSE_FUR_GLASS`, `CUBE_METAL_02`). Teksturene er utsatt.

### 13.3 De to `EQ_BOAT_01.chv` (`chv_compare_2a.py` → `chv_compare_2a_result.txt`)
| | Graphics.wd | DLC_PIRATES_PC.wd |
|---|---|---|
| Utpakket | 1 038 766 B, sha 7c74f8a5… | 1 036 840 B, sha d10338d0… |
| Mesh-noder / punkter | 15 / 14 371 | 14 / 14 371 |

- **12 av 15 mesh-noder er identiske**: samme punkter, flater, shader og teksturer. Det gjelder skrog, ror, flagg og seil.
- Forskjellen er bare i `Sail_Maszt_msh`:
  - Graphics har en del på 380 punkter med `debug_hs.efx` og materialnavn `!UnknownShader!`, uten tekstur. Den er ødelagt.
  - I DLC er de 380 punktene slått sammen med metalldelen (1531 → 1919). Tredelen har 8 punkter færre (127 → 119).
- Resten av forskjellene er SelfID-nummerering og materialfeltene til den fjernede debug-delen.
- **Konklusjon: DLC-utgaven er en rettet utgave av samme modell. Begge bruker samme `ANI_EQ_BOAT_01.chm` (bare i Graphics.wd).**

### 13.4 Hvilken `.chv` som lastes – **UKJENT**
- Arkivdata viser at DLC_PIRATES_PC.wd har 209 stier som også finnes i Graphics.wd (82 vdf, 48 dds, 46 chv …). Update11/12/13/20 har 65/11/8/23. Dette er typisk for overstyrende pakker, så **ANTATT: DLC vinner**. Det er ikke bevis, fordi arkivene ikke sier noe om rekkefølgen.
- Den bevist regelen («den som sorterer sist i `Mods` vinner», `rc-kollisjon-prosedyre.md` C.9) gjelder `Mods`-mappa, ikke `WDFiles`.
- **Trygge statiske måter å avgjøre det på:**
  1. Spore i `TwoWorlds2_DX10.exe` (statisk) funksjonen som lister `WDFiles\*.wd`, i hvilken rekkefølge den monterer dem, og hva oppslaget gjør med lik sti (første eller siste treff).
  2. Alternativt, senere og bare med godkjenning: FILELOG-test-exe-en viser hvilket arkiv fila leses fra. Det er en spilltest og gjøres ikke nå.
- **Betydning for skonnerten: liten.** Vår modell får eget navn og blir aldri en overstyring av `EQ_BOAT_01`. Spørsmålet gjelder bare hvilken referanse vi sammenligner med. Til da brukes DLC-utgaven som referanse, fordi den ikke har debug-delen. De 12 identiske nodene gir uansett samme mål.

### 13.5 Neste stoppkontroll (statisk, før noe bygges)
1. **Shadere:** sjekk de fem RC-shaderne mot TW2s egen shaderliste. Utvid `SHADER_MAP` der de mangler.
2. **Punktformat:** gjør om de 12 fmt-2/44 B-nodene med `fix_shaders`. Kontroller at alle 397 mesh-noder er fmt 1 (36/52 B) og byte-like ellers.
3. **Delplassering:** sett sammen riggnivå 1 (82 deler) offline fra `Ship_11_2.cfg`-transformene til én modell. Sjekk mål (351×105×53 skrog, rigghøyde ≈252) mot fase 2b §4.
4. Svar på 13.4 (1) hvis det trengs før vi velger referanse.

Ingen spillmappe-endring, ingen mod-bygging og ingen spilltest i noen av disse.

## 14. Statisk modellarbeid: shadere, punktformat, sammensetting av nivå 1 (23.12)
Alt er gjort i arbeidsområdet (`/home/claude/rc_ship_2a`) og repoet. Ingenting er skrevet til PC-en. Det er ikke hentet ut teksturer, ikke sporet i exe-en og ikke bygget noe mod.

### 14.1 Shaderkartlegging (`shadermap_2a.py` → `shadermap_2a_result.txt`)
Kilden for TW2s shadere er `Startup.wd\Shaders` (`*.efo`), sammenlignet uten skille på store/små bokstaver. RC-skipet bruker **9 shadernavn**: **6 finnes** i TW2 under samme navn (metal, diffonly, diffonly_hs, lightmap_hs, lightmap, metal_alpha), og **3 mangler** og erstattes (lightmap_sss, Chrome_window, Chrome_glass). Til sammen 281 noder, som er nøyaktig de tegnbare nodene i 14.2 (`diff_convert_2a_result.txt` del D).

| RC-shader | Noder | Brukes til | TW2 | Tiltak |
|---|---|---|---|---|
| metal | 176 | det meste av treverk og metall | finnes | ingen |
| diffonly | 78 | tau, tønner, luker, seilduk-kanter | finnes | ingen |
| lightmap_sss | 12 | alle seil (SAIL_01_A, SQSAIL_01/02, STAYSAIL_01) | **mangler** | → `lightmap` |
| diffonly_hs | 4 | tau (LINES), ratt | finnes | ingen |
| Chrome_window | 4 | lanterneglass | **mangler** | → `chrome` (øya-regelen) |
| lightmap_hs | 3 | kanon | finnes | ingen |
| Chrome_glass | 2 | lanterneglass | **mangler** | → `chrome` |
| lightmap | 1 | galionsfigur | finnes | ingen |
| metal_alpha | 1 | flagget (FLAG_01) | finnes | ingen |

Begrunnelse:
- `lightmap_sss` og `lightmap` har samme tre teksturplasser (diffus, plass 1, lysmap), og begge er skyggevarianter.
- **BEVIST** i TW2s egne data: `lightmap.efx` bruker punktformat 1 på 36 B (`mainmenu_01_1.vdf`).
- `Chrome_glass` → `chrome` er ANTATT. Det følger samme mønster som `Chrome_window` → `chrome` fra øya.

### 14.2 Punktformat og kontrollsummer (`convert_2a.py`, `check_convert_2a.py`, `diff_convert_2a.py` → `*_result.txt`)
- De 12 fmt-2-nodene er nøyaktig de 12 `lightmap_sss`-seilnodene.
- Fmt 2 (44 B) er fmt 1 (36 B) med en tredje UV bakerst. Det samme mønsteret har TW2-båten (52 → 60 B).
- Konverteringen kutter derfor byte 36–44 og setter formatbyten til 1. Øya kuttet i stedet UV 2, men det gjaldt `multimetal`→`metal` og er en annen shader.

**Fordeling av de 397 mesh-nodene** (noder med `NumVertexes` + `Vertexes`, i de 50 vdf-ene; `diff_convert_2a_result.txt` del B):

| Gruppe | Før | Etter konvertering |
|---|---|---|
| Tegnbare, fmt 1, 36 B | 262 | 274 (= 262 + de 12 seilnodene) |
| Tegnbare, fmt 1, 52 B (`_hs`) | 7 | 7 |
| Tegnbare, fmt 2, 44 B (seil, `lightmap_sss`) | 12 | 0 |
| **Sum tegnbare** | **281** | **281** |
| Uten materiale: blend-shape-mål for seilformer (`FLAT1`, `SHRINK` …), 16 B, ikke tegnet | 116 | 116 (urørt) |
| **Sum** | **397** | **397** |

**De 12 seilnodene er en del av de 281, ikke et tillegg.** De 116 blend-shape-målene er inkludert i de 397. Kontrollsum etter konvertering: 274 + 7 + 116 = 397 (`check_convert_2a_result.txt`).

**To ulike kontroller, som ikke må blandes:**
1. **Parser-round-trip på originalene** (`diff_convert_2a_result.txt` del A): 50 av 50 originale vdf gir de samme bytene etter `load → dump`. Det viser at parseren ikke endrer noe av seg selv. Det samme gjaldt alle 72 uttrukne modell/material-filer (§13.2).
2. **Forventede konverteringsdiffer, original → kopi** (del C):
   - **44 filer er byte-like** med originalen.
   - **6 filer er endret:** `PARTS/LAMP_01.vdf`, `PARTS/LAMP_02.vdf`, `SAIL_01/SAIL_01_A.vdf`, `SQSAIL_01/SQSAIL_01.vdf`, `SQSAIL_02/SQSAIL_02.vdf` og `STAYSAIL_01/STAYSAIL_01.vdf`.
   - Endringene, felt for felt:
     - `ShaderName` i 18 materialnoder: 12 × `lightmap_sss.efx`→`lightmap.efx` (verdien 16→12 B), 4 × `Chrome_window.efx`→`chrome.efx` (17→10 B) og 2 × `Chrome_glass.efx`→`chrome.efx`. Bare navnet byttes, og teksten etter navnet er den samme.
     - `VertexFormat` i de 12 seilnodene: byte 0 går fra 2 til 1, og resten er likt.
     - `Vertexes` i de samme 12 nodene: 44→36 B per punkt. Byte 0–35 i hvert av de 5 635 punktene er like, og 45 080 byte er fjernet totalt.
   - **Ingen andre felt er endret, og ingen noder er lagt til, fjernet eller flyttet.**
   - At de konverterte kopiene også leses og skrives tilbake byte-likt (`check_convert_2a_result.txt`, første linje), viser bare at de er velformede. Det sier ikke at de er like originalene.

Alle 281 tegnbare noder er etter konverteringen fmt 1 med riktig bytebredde (36, eller 52 for `_hs`). Alle bruker en shader som finnes i TW2, og alle flateindekser er gyldige: **0 avvik**.

### 14.3 Sammensetting av nivå 1 (`assemble_2a.py` → `assemble_2a_level1.json/.png`)
**Transform per part:** `world = t + R·s·A(p)`, med `A(x,y,z) = (−x, z, y)` og `R = Rz(−rx)·Rx(ry)·Ry(−rz)`. Forelderkjeden brukes først.
- cfg-rammen: x er tvers, y er forover, z er opp.
- **BEVIST** fra data: i modellrommet er y opp og z forover. Bovsprydet går 0→150 i +z, og seilene henger i −y.
- Rotasjonsfortegnene er tilpasset slik at vantenes nedre ender treffer vantbenkene. Snittavviket er ≈10 enheter (`conv_search_2a_result.txt`), som tilsvarer festet på selve benken.
- Speilfortegnet på x (−x, som TW2/RP-regelen) og rekkefølgen på rotasjonene er **ANTATT**. Testen skiller dem ikke, og forskjellen er liten fordi nesten alle parter bare har én vinkel.

Resultat: 82 parter, 50 modeller, 359 610 punkter. Tre ortografiske visninger viser et sammenhengende skip:
- vantene går til benkene
- rærne står tvers på formasten
- gaffelseilet går akterover
- klyveren går fra formasten til bovsprydet
- galionsfiguren sitter i baugen

| Mål | Fase 2b-tall | Sammensatt modell | Kommentar |
|---|---|---|---|
| Skrog lengde | 351 (RC-kollisjonsbokser) | 345,6 (y −197,9…147,7) | Stemmer innen 1,6 %. |
| Skrog bredde | 105 (bokser) | 97,8 | Boksene er romsligere enn den synlige modellen. |
| Skrog høyde | 53 kjøl–rekke (bokser) | 77,5 (z −32,6…44,9) | Ikke samme mål. Den synlige modellen har akterkastell og kjøl med. |
| Rigg | ≈252 | 289,6 | 252 var **sokkelhøyden** til mastetoppen (cfg z 249,9). Selve mastetopp-modellen er 39,6 høy. |
| Hele skipet | – | 155,8 × 488,7 × 322,2 | Bredde med rær, lengde med bovspryd og akter, høyde fra kjøl til topp. |

z = 0 er cfg-origo, **ikke** vannlinja. Vannlinja bestemmes av flytepunktene (§8/§11).

### 14.4 Uløst før neste steg
1. **Plass 1 i seilene:** `lightmap` leser plass 1 som bump, men RC-seilene har `SHIP_SAIL_DEST.dds` der (skademaske). Det trenger en nøytral bump-tekstur eller en annen shader. Tas i teksturrunden.
2. **UV-valg i seilene:** det er UKJENT om lysmap-UV-en er UV 2 (beholdt) eller UV 3 (kuttet). UV 3 er konstant i noen noder, så UV 2 er valgt. Begge varianter kan lages.
3. **Speil og rotasjonsrekkefølge** (14.3) er ANTATT. Det synes bare på asymmetriske deler (anker på +x-siden, kanonene).
4. **Blend-shapes:** det er ANTATT at TW2 ignorerer dem. De kan fjernes fra kopien hvis det skulle bli nødvendig.
5. **Kollisjon** er ikke laget ennå: spor A (båt-.phs) og spor B (§0-koking) står igjen. Det samme gjelder teksturer og lasterekkefølgen (13.4).

## 15. Kontrollrunde på sammensettingen (23.12)
Statisk, i repoet og arbeidsområdet. Ingenting er skrevet til PC-en, og exe-en er ikke sporet.

### 15.1 Koordinatsettet i seilene – **BEVIST i shaderkoden**
`.efo`-filene har shaderprogrammene som tekst. Hvilket koordinatsett som leser hvilken teksturplass (hovedpasset, `VertexShaderMain`/`PixelShaderMain`):

| Shader | Plass 0 (diffus) | Plass 1 | Plass 2 (lysmap) |
|---|---|---|---|
| RC `lightmap_sss` | TEXCOORD1 (`IN.UV`) | **TEXCOORD5** (`IN.UVBM`), som er `SHIP_SAIL_DEST.dds` (skademaske) | **TEXCOORD2** (`IN.UVLM`) |
| TW2 `lightmap` | TEXCOORD1 | TEXCOORD1 (bump, samme UV som diffus) | TEXCOORD2 |

Kilder: `rc/x_startup/Shaders/lightmap_sss.efo` (`_UV5.xy = gl_MultiTexCoord1`, `_UV5.zw = gl_MultiTexCoord2`, `gl_TexCoord[1].xy = gl_MultiTexCoord5`, `texture2D(Slot_2, gl_TexCoord[0].zw)`) og `Startup.wd/Shaders/lightmap.efo` (TEXCOORD1/2, plass 2 på `.zw`).

- **Lysmapet bruker altså UV 2 i begge spillene.** Den tredje UV-en (TEXCOORD5) brukes bare til skademasken.
- Konverteringen i §14.2 beholder diffus-UV og lysmap-UV og kutter bare skademaske-UV-en. Valget er riktig.
- Det stemmer også med dataene: den tredje UV-en er konstant i noen noder, altså uskadet område.
- Hvilke byte i punktet som gir hvilken TEXCOORD, er satt av punkt-deklarasjonen i exe-en. At UV 1 ligger i byte 20–27, UV 2 i 28–35 og UV 3 i 36–43, er **ANTATT**. Det støttes av at fmt 1 har nøyaktig to UV-er og at TW2s `lightmap` på fmt 1/36 B bruker TEXCOORD1 og 2 (`mainmenu_01_1.vdf`).
- Følge for teksturrunden (uendret): plass 1 i seilene må få en nøytral bump. Skademasken kan ikke brukes der, siden TW2 leser plass 1 som bump med diffus-UV.

### 15.2 Seilvariantene (116 blend-shape-mål) – TW2 **ignorerer dem trolig ikke**
- TW2-exe-en har feltnavnene `BlendShape`, `FirstFrame` og `LastFrame` som egne strenger, og har kode for `MeshManager/BlendShapeMesh.cpp`. TW2 har altså blend-shape-støtte og vil trolig lese nodene.
- `BlendTangent` finnes **ikke** i TW2-exe-en. Den finnes i RC sin, og det gjør også målnavnene `FLAT1` og `SHRINK`, som RC-koden styrer seilene med.
- Den lokale søket fant ingen TW2-modell med blend-shapes å sammenligne formatet med.
- **Konklusjon:** «TW2 ignorerer dem» er ikke støttet. Hvordan TW2 leser RCs blend-shape-format (16 B per punkt, med `BlendTangent`), og om noe vekter dem, er **UKJENT**.
- **Forslag, ikke utført:** fjern de 116 nodene fra byggekopien. Seilene får da grunnformen sin, som er de tegnbare punktene. Det fjerner en ukjent uten å endre noe som tegnes. Dette er reversibelt fordi originalene står urørt.

### 15.3 Speiling og rotasjonsrekkefølge – fortsatt **UKJENT**, men avgrenset
Fra `mirrorcheck_2a.py` og `rotcheck_2a.py` (→ `*_result.txt`):
- **Skroget er speilsymmetrisk.** De 7 skrogmodellene avviker fra speilbildet sitt med median 0,00, 99 % ≤ 0,43 og maks 1,75 enheter. Skrogformen kan derfor ikke avgjøre speilet.
- **Ensidige parter** (rekker, tønner, hauger, tau, anker, pumpe; 34 stk): `(−x,z,y)` passer best for 10, `(x,z,y)` for 16, og 8 er like. Summen av avstandene er 197,8 mot 190,7. Det er ingen entydig forskjell, og ingen part krever ett av speilene.
- **Rotasjonsrekkefølgen** betyr lite:
  - 32 parter har mer enn én vinkel. 11 flytter seg mer enn 1 enhet mellom de 6 rekkefølgene, og maks er 6,4 enheter (vantene, som er 144 lange).
  - Testen med vant mot vantbenk gir snitt 2,3–3,5 enheter for alle rekkefølgene (PYR 2,27, YPR 3,08). Det er ikke et entydig valg.
  - YPR beholdes. Feilen er høyst 6,4 enheter i riggen og under 3 på dekket.
- **Hva speilet betyr:** hele skipet blir speilvendt eller ikke, for eksempel hvilken side ankeret og pumpa står på, og hvilken vei galionsfiguren vender. Sammenhengen mellom delene er den samme i begge.
- **Trygge statiske måter å avgjøre det på:**
  1. Spor i RC `game.exe` funksjonen som leser `part`-linjene og bygger matrisen.
  2. Se på en asymmetrisk tekstur, for eksempel flagget eller en med tekst, når teksturene hentes. Speilvendt tekst avslører valget.
- Ingen av delene er gjort nå.

### 15.4 Status for §14.4
| Punkt | Status |
|---|---|
| UV-valg i seilene | **Avklart** (15.1): UV 2 er lysmapet. |
| Plass 1 i seilene | Uendret. Trenger nøytral bump i teksturrunden. |
| Speil og rotasjonsrekkefølge | **UKJENT**, men avgrenset (15.3). |
| Blend-shapes | Antakelsen er **omgjort**. TW2 har blend-shape-kode, så formatet er UKJENT. Forslag: fjern dem fra byggekopien. |
| Kollisjon, teksturer, lasterekkefølge | Ikke startet. |

## 16. Seilvariantene (blend-shapes): RC-format mot det TW2 kan lese (23.12)
Byggekopien (`conv/`) er **urørt**. Ingen varianter er fjernet. Kilde: `tools/rc_ship/fase2a/blendshape_2a.py` → `blendshape_2a_result.txt`. Analysen er statisk, på `tw2.exe` og RC `game.exe` og de uttrukne vdf-ene.

### 16.1 Feltnavn → id (BEVIST)
- Begge exe-ene har en tabell med feltnavn i poster på 0x208 B. Id-en er indeksen (`Vertexes` = 0x0c).
- At id-ene stemmer, er bekreftet ved at TW2-koden ber om 0x0e/0x0c/0x1e/0x1f, som er NumVertexes/Vertexes/FirstFrame/LastFrame.
- **Id 0–240 har samme navn i begge spillene.** Blant dem er `BlendShape` (0xaa), `Name` (0x1), `ChildCount` (0x4), `Type` (0x1c), `NumVertexes`, `Vertexes`, `FirstFrame` og `LastFrame`.
- **`BlendTangent` (RC-id 0xfd) finnes ikke i TW2.** Det samme gjelder 31 andre RC-navn, men ingen av dem forekommer i skonnertens filer.

### 16.2 RC-seilenes struktur (BEVIST fra dataene)
- Hver mesh-node med `BlendShape`-flagg har en beholder `0xFFFF0010`.
- Under den ligger ett barn per mål med `Name` og `ChildCount`. Under det igjen ligger en node med `FirstFrame`, `LastFrame`, `Type` (= 2), `NumVertexes`, `Vertexes` (16 B per punkt) og `BlendTangent` (4 B per punkt).
- 116 mål med punkter: FLAG_01 20, SAIL_01_A 32, SQSAIL_01 24, SQSAIL_02 24 og STAYSAIL_01 16. **Rettelse (§17):** det finnes i tillegg ett tomt mål, FLAG_01 `FLAT1`, med `NumVertexes` 0 og uten `Vertexes`. Totalt er det altså 117 mål. Det tomme målet er ikke en mesh-node og endrer ikke tellingen på 397.
- Målnavnene er SHRINK, FLAT1–3, BEND1–3 og DEST_001–004. **Flagget har også blend-shapes**, ikke bare seilene.
- 4. dword i hvert målpunkt er ikke 0. Det er pakkede data, trolig en normalendring.

### 16.3 Det TW2-koden leser (BEVIST statisk, `BlendShapeMesh.cpp`)
- `0xb84d57`: mesh-lesingen går inn i barnet `0xFFFF0010`. Det er **samme beholder-id som RC bruker**.
- Leseren for ett mål (`0xb81cf0`):
  - Den leser `NumVertexes` (0x0e) og `Vertexes` (0x0c) som **NumVertexes × 16 B**. Det er **samme bredde som RC**.
  - Deretter leser den `FirstFrame` (0x1e) og `LastFrame` (0x1f), og LastFrame begrenses til NumVertexes.
  - Til slutt setter den **4. dword i hvert punkt til 0**.
- Den ber ikke om `Type`, og det finnes **ingen lesing av `BlendTangent`**.
- **Konklusjon om formatet:**
  - Posisjonsdelen av RCs mål har nøyaktig det oppsettet TW2s leser forventer.
  - RCs 4. dword og `BlendTangent` blir ikke brukt av TW2.
  - Seilene ville trolig få riktige formendringer, men uten RCs tangent- og normalkorrigering. Det betyr litt feil lys på bøyde seil.
  - Dette er ANTATT. Det følger av koden, men er ikke kjørt.

### 16.4 Fortsatt UKJENT
1. **Ukjent feltnavn:** hva TW2s tre-leser gjør når den møter `BlendTangent`, et navn den ikke har id for. Den kan hoppe over feltet, gi id −1 eller stoppe. Øyas 56 RC-modeller, som er bevist i spillet, hadde ingen ukjente feltnavn og ingen blend-shapes, så det finnes ingen bevis fra spillet.
2. **Ytre lag:** at mål-nivået (`Name`/`ChildCount` → node 0) leses slik RC har det, er ANTATT. Det ytre laget (`0xb836d0`) er ikke sporet til bunns.
3. **Hva som styrer vektene:** RC-koden styrer målene etter navn (`FLAT1`, `SHRINK` …, som finnes i RC-exe-en). Ingen av navnene finnes i TW2-exe-en. Om noe i TW2 gir dem vekt, for eksempel via FirstFrame/LastFrame eller animasjon, er UKJENT. Det er derfor ikke vist at sletting ville fjerne bevegelse i TW2, og heller ikke at variantene gir bevegelse der.

### 16.5 Minste trygge neste kontroll (statisk, foreslått, ikke utført)
- Spor én funksjon i `tw2.exe`: oppslaget fra feltnavn til id, altså sammenligningen mot 0x208-tabellen når en vdf leses, og se hva som skjer når navnet ikke finnes. Det avgjør punkt 1.
- Er svaret «hoppes over», er kopien som den er lesbar for TW2. Er svaret «feil eller stopp», er det minste inngrepet å fjerne **bare `BlendTangent`-feltet** (116 felt, 4 B per punkt). Alle mål beholdes da, og TW2 bruker uansett ikke feltet.
- Ingen av variantene lages før du sier ja.

## 17. TW2s tre-leser og ukjente feltnavn (statisk sporing, 23.12)
Byggekopien er urørt. Ingen felt eller varianter er fjernet. Bevis: `tools/rc_ship/fase2a/trace_reader_2a.py` → `trace_reader_2a_result.txt`, med instruksjonene og adressene som bærer hver konklusjon, og `sim_reader_2a.py` → `sim_reader_2a_result.txt`.

### 17.1 Slik leser TW2 et felt (BEVIST statisk)
- **Leserklassen:** vdf-er leses av klassen med vtabell `0xcc8a24`. Feilstrengene viser at det er `.\Parser\read_binary_parser.cpp`.
- **Id blir navn:** felt-id-er gjøres om til **navn** før oppslaget (`0xa9f6e0`). Posten er `0xd985f0 + id·0x208`, navnet ligger på post+8, og deretter kalles `vt+0x08`/`vt+0x20` med navnet.
- **Oppslaget** (`0xaa3ff0`) er en **trekk-lesing** og leser ikke alle feltene i noden på forhånd:
  1. Søk til **nodens start** (`0xaa40b8`). Hvert oppslag starter forfra, så **rekkefølgen på feltene spiller ingen rolle**.
  2. Les én merkebyte. 1 betyr felt, 2 betyr barnenode, og alt annet gir feilen «Error inside» og avbrudd (`0xaa4129`).
  3. **Felt:** les et hode på 9 B (størrelse, type, navnelengde). Bare hvis navnelengde **og** type stemmer, leses navnet og sammenlignes byte for byte (`0xaa41da`–`0xaa4247`). Ellers hopper leseren `størrelse − 9` relativt (`0xaa425d`).
  4. **Barnenode:** les 8 B (størrelse, id) og hopp `størrelse − 8` (`0xaa4196`).
  5. Stopp ved nodens slutt (`0xaa40d0`).
- **Inn i barn** (`0xaa4d10`, `vt+0x44`) skanner på samme måte. Felt hoppes over med `størrelse − 9` uten at navnet leses. Finnes ikke barnet, returneres 0 uten feil (`0xaa500c`).

**Svar på spørsmålet:** et ukjent feltnavn som `BlendTangent` blir **aldri etterspurt**, og det blir **hoppet over sammen med verdien sin, ved hjelp av postens egen størrelse**. Det gir verken feil eller loggmelding, og resten av noden kan ikke forskyves eller feiltolkes. Det eneste som kunne forskyve lesingen, er en ugyldig merkebyte eller en størrelse som går forbi nodens slutt, og ingen av delene finnes i filene (17.3).

### 17.2 Hele blend-shape-veien (BEVIST statisk)
1. `0xb84d57`: inn i barn `0xFFFF0010`.
2. `0xb84d89`–`0xb84dcb`: mål `i = 0, 1, 2, …`. Hvert mål åpnes med `vt+0x44(i)`, og listen slutter ved første manglende `i`.
3. `0xb836d0`: inn i mål `i`. Les `Name` (id 1, tekst) og `ChildCount` (id 4), og les deretter `ChildCount` noder.
4. `0xb81cf0`: inn i node `k`. Les `NumVertexes` (0x0e).
   - Er tallet ≤ 0, stopper leseren der (`0xb81d3d` → `0xb81dd2`).
   - Ellers leser den `Vertexes` (0x0c) som NumVertexes × 16 B, `FirstFrame` (0x1e, valgfri) og `LastFrame` (0x1f, valgfri), og setter 4. dword i hvert punkt til 0.

Dette er nøyaktig RCs struktur (§16.2): beholder → mål 0, 1, … med `Name`/`ChildCount` → node 0 med dataene.

### 17.3 Kontroll mot dataene (`sim_reader_2a.py`)
Reglene i 17.1/17.2 er spilt av på de rå bytene i alle 50 RC-vdf-ene:
- 15 beholdere og 117 mål/noder.
- 116 noder med punkter: `NumVertexes`, `Vertexes` (= NumVertexes × 16 B), `FirstFrame` og `LastFrame` blir funnet.
- 1 tomt mål (FLAG_01 `FLAT1`, 0 punkter), som TW2 stopper tidlig.
- `BlendTangent` ligger i alle 116 nodene og blir hoppet over med sin egen størrelse.
- Alle poster går opp i nodenes størrelse, og det finnes ingen ukjente merker.

### 17.4 Det som fortsatt ikke kan bevises statisk
1. **Leserobjektet:** at mesh-lastingen faktisk bruker dette leserobjektet (vtabell `0xcc8a24`) for vdf-er, er ANTATT. Det er den eneste binære leserklassen. `0xcc8d44` er skriveren (`write_binary…`). Objektet blir likevel opprettet ved kjøring.
2. **Vektene:** hva som gir målene vekt i TW2 (RC styrer dem etter navn), og om seil eller flagg dermed beveger seg, er UKJENT.
3. **Tegningen:** hvordan TW2 tegner med RCs målpunkter (4. dword nullstilt, ingen tangent) er UKJENT. Det kan bare ses i spillet.
4. **Mesh-nivået:** mesh-nivåets egne felt (`BlendShape`-flagget og de andre) er ikke sporet her. Det gjelder bare blend-shape-veien.

### 17.5 Tryggeste neste kontroll
- Den statiske delen er ferdig for feltlesingen: **kopien kan stå som den er, med `BlendTangent` og alle 117 mål**, og det er ikke behov for å fjerne noe.
- Neste kontroll er da den første spilltesten, og det er Rancors beslutning når den skal gjøres:
  - Et isolert testbygg med bare skonnerten (eller bare ett seil) på RC-øya.
  - Med filloggen fra test-exe-en for å se at vdf-en leses uten «Required key not found» eller «Error inside».
  - Ser vi seilene i grunnform og ingen krasj, er punkt 1 og 3 i 17.4 avklart. Bevegelse (punkt 2) er en egen sak.

## 18. Seilene: TW2-seil mot RC-seil med TW2-shader, og valgt vei (23.12)
Statisk. Live-spill, staging, `conv/` og eksisterende assets er urørt.

### 18.1 TW2-båtens seil (fra de uttrukne filene)
- `EQ_BOAT_01.chv` (DLC) har `Sail_Bones_smooth_msh`: 286 punkter, **skinnet** (bundet til båtskjelettet og animert av `ANI_EQ_BOAT_01.chm`), `lightmap_3uv_hs.efx`, fmt 2/60 B.
- Teksturene er `Eq_boat_sail.dds`, `Eq_boat_sail_bump.dds` og `Eq_boat_light1.dds`. Alle tre ligger i `Graphics.wd\Textures`.
- Størrelse i modellrommet: ett slette-/luggerseil, ≈ 56 høyt (y 13–69,5) og ≈ 30 langt (z −19…11). `EQ_BOAT_01_FAKE.vdf` har en statisk kopi (`sail_msh`, 242 punkter) av samme seil.

### 18.2 RC-skonnertens seil i den sammensatte modellen (§14.3)

| Seil | Plassering | Størrelse |
|---|---|---|
| SQSAIL_01 (råseil) | like foran formasten (mast y 49–62, seil y 69–78) | 156 bredt, z 47–152 |
| SQSAIL_02 (toppseil) | z 149–251. Masttoppen er ved 252 | 123 bredt |
| SAIL_01_A (gaffelseil) | fra aktermasten (y −77) akterover til y −179, z 63–234. Masta går til 215, toppen til 250 | – |
| SAIL_01 (klyver) | fra formasten (y 75) til bovsprydet (y 215) | – |

Alle henger der de skal i forhold til master og rær.

### 18.3 Sammenligning og valg
- **Gjenbruk og skalering av TW2-seilet: avvist.**
  - Det er ett seil, men skonnerten trenger fire ulike: to råseil, et gaffelseil og en klyver.
  - Skalaen måtte vært ulik per seil og ujevn (≈ 2,5–5×).
  - Seilet er skinnet til TW2-båtens skjelett, så det kan ikke brukes som løs del uten det skjelettet.
- **RC-seilmesh med TW2-shader: valgt.** Shaderkoden (§15.1) viser:
  - TW2 `lightmap_3uv` leser nøyaktig samme koordinatsett som RC `lightmap_sss`: plass 0 via TC1, lysmap via TC2 og plass 1 via TC5. Forskjellen er at TW2 bruker plass 1 som **bump**, mens RC bruker den som skademaske.
  - TW2 `lightmap` med fmt 1/36 B er **bevist** i TW2s egne data, og fmt 1/36 B er bevist tegnet i spillet (øya). Fmt 2/44 B ble ikke tegnet på øya, og fmt 2/44 B uten `_hs` er ikke sett i noen TW2-modell.
  - Derfor beholdes konverteringen i `conv/` (`lightmap`, fmt 1/36 B). `lightmap_3uv` med RCs originale 44 B blir ikke brukt, fordi det er en ubevist variant.
- **Plass 1 (bump)** settes til TW2s egen `Eq_boat_sail_bump.dds` i stedet for RCs skademaske.
  - Fordelen er at den har riktig bumpformat for TW2-shaderen (TW2 bruker den selv), og at det ikke trengs noen ny fil.
  - At den ser riktig ut med RC-seilenes UV, er ANTATT. Den samples med diffus-UV, slik TW2 alltid gjør med `lightmap`.

### 18.4 Kandidat (ikke-destruktiv), `cand_sails_2a.py` → `cand_sails_2a_result.txt`
- **Ny mappe** `rc_ship_2a/cand_seil/Models/SHIPS/` med de 4 seil-vdf-ene. De er kopier fra `conv/` der **bare `TexS1`** er endret i de 12 seilmaterialene (`SHIP_SAIL_DEST.dds` → `Eq_boat_sail_bump.dds`).
- Kontroll mot `conv/`: 12 felt er endret, 0 andre, og strukturen er lik. `conv/` er fortsatt byte-lik med en ny konvertering.
- **Delliste** `tools/rc_ship/fase2a/kandidat_skonnert_2a.tsv`: 83 rader (skrog + 82 parter). Hver rad har del, id, forelder, modellfil, kilde (`cand` for de 4 seilene, ellers `conv`), sha256 og transform (`tx ty tz`, `rx` = gir, `ry` = stamp, `rz` = rull, skala), slik `assemble_2a.py` bruker dem (§14.3).

### 18.5 Valgt vei og neste steg
- **Vei:** RC-seilmesh + TW2 `lightmap` + `Eq_boat_sail_bump.dds` på plass 1. Blend-shapes og `BlendTangent` beholdes (§17).
- **Ett neste steg:** et teksturuttrekk med samme metode som 2a. Det er de RC-teksturene kandidaten refererer til, og bare de. Skript og manifest gjøres statisk først, og Rancor kjører én gang etter godkjenning.
- **Isolert test nå:** ikke nødvendig og lite nyttig. Uten teksturer ville den bare vise flate, utekstrerte flater. Den første isolerte visuelle testen (skonnerten som statisk modell på RC-øya, med FILELOG) bør komme etter teksturuttrekket. Da får vi svar på lesing, tegning, seilshader og blend-shapes i én kjøring.

## 19. Teksturuttrekk for kandidaten – avgrensning og skript (forberedt, ikke kjørt, 23.12)
Filene ligger i `tools/rc_ship/fase2b_tex/` (se README der). Ingenting er kopiert til spillmappa eller kjørt.

### 19.1 Avgrensning (`tex_scope_2b.py`)
- Kandidaten refererer til **38 teksturnavn** (uten skille på store/små bokstaver): **37 fra RC** og **1 fra TW2** (`Eq_boat_sail_bump.dds`, gjenbrukes ved navn).
- Avstemming mot «39» i §14.1: originalene hadde 39 navn med store/små, som er 38 uten, fordi `SHIP_GEN_WOOD_02_BUMP`/`_bump` er samme fil. `SHIP_SAIL_DEST.dds` er tatt ut av kandidaten, og TW2-bumpen er lagt til. Det gir 38.
- **Ingen navnekollisjon:** ingen av de 37 RC-navnene finnes i noen TW2-arkiver (Graphics, Update11/12/13/20, DLC). De kan derfor ikke overstyre TW2-teksturer.
- Ingen av dem finnes i RCs `update0.wd`, så RC har ingen nyere utgave. Alle har flagg 1 og ingen er kryptert. Til sammen er det 48,9 MB lagret og 70,2 MB utpakket, og den største er 10,2 MB.
- `Eq_boat_sail_bump.dds` ligger i TW2 `Graphics.wd` (125 kB lagret).

| Tekstur | Kilde | Brukes i | Lagret B |
|---|---|---|---|
| `BUILDING_GEN_WINDOWS_GLASS_01.DDS` | RC | LAMP_01, LAMP_02 | 640571 |
| `building_gen_windows_glass_01_bump.dds` | RC | LAMP_01, LAMP_02 | 173942 |
| `BUILDING_GEN_WINDOWS_GLASS_02.dds` | RC | LAMP_01, LAMP_02 | 131392 |
| `BUILDING_GEN_WINDOWS_NIGHT_ILLUMINATION_01.dds` | RC | LAMP_01, LAMP_02 | 818 |
| `cannon_01.dds` | RC | CANNON_01 | 4092578 |
| `cannon_01_BUMP.dds` | RC | CANNON_01 | 10197176 |
| `cannon_02.dds` | RC | CAPSTAN_01, PUMP_01 | 1648817 |
| `cannon_02_bump.dds` | RC | CAPSTAN_01, PUMP_01 | 4506441 |
| `cannon_AO1.dds` | RC | CANNON_01 | 178615 |
| `CUBE_METAL_02.dds` | RC | LAMP_01, LAMP_02 | 101307 |
| `Eq_boat_sail_bump.dds` | TW2 (gjenbruk, valgt) | SAIL_01_A, SQSAIL_01, SQSAIL_02, STAYSAIL_01 | – |
| `HOUSE_FUR_GLASS.dds` | RC | LAMP_01, LAMP_02 | 93 |
| `PORT_barrel.dds` | RC | BARREL_01, BARREL_02, CRATE_01, PILE_01, PILE_02, PILE_03 | 522457 |
| `SHIP_DECK_00.dds` | RC | SHIP_01_1, SHIP_01_2, SHIP_01_3, SHIP_01_4, SHIP_01_5, SHIP_01_6 | 1014838 |
| `SHIP_DECK_00_BUMP.dds` | RC | SHIP_01_1, SHIP_01_2, SHIP_01_3, SHIP_01_4, SHIP_01_5, SHIP_01_6 | 2448025 |
| `SHIP_FLAG_01.dds` | RC | FLAG_01 | 206752 |
| `SHIP_FLAG_01_BUMP.dds` | RC | FLAG_01 | 593405 |
| `SHIP_GALION_01.dds` | RC | GALION_01 | 282338 |
| `SHIP_GALION_01_bump.dds` | RC | GALION_01 | 973905 |
| `SHIP_GALION_01_lm.dds` | RC | GALION_01 | 524585 |
| `SHIP_GEN_BLACK.dds` | RC | HATCH_01, HATCH_03 | 64 |
| `SHIP_GEN_PLANKS_03.dds` | RC | MAST_01_A, MAST_02_A, MAST_02_B | 350761 |
| `SHIP_GEN_PLANKS_03_BUMP.dds` | RC | MAST_01_A, MAST_02_A, MAST_02_B | 950555 |
| `SHIP_GEN_ROPE_01.dds` | RC | BOWSPRIT_01_A, FLAG_01, LINES_01, LINES_02, LINES_03, MAST_01_A, MAST_02_A, MAST_02_B, STEERING_WHEEL_01 | 36901 |
| `SHIP_GEN_WOOD_01.dds` | RC | ANCHOR_01, ANCHOR_HOLDER_01, BOWSPRIT_01_A, CAPSTAN_01, CRATE_01, CRATE_02, HATCH_01, HATCH_03, LAMP_01, LAMP_02, LINE_01, MASTTOP_05, MAST_01_A, MAST_02_A, MAST_02_B, MAST_HOLDER_02, PILE_01, PILE_02, PILE_03, PUMP_01, ROPE_01, ROPE_02, ROPE_03, ROPE_HOLDER, ROPE_HOLDER_02, SAIL_01_A, SHIP_01, SHIP_01_1, SHIP_01_2, SHIP_01_3, SHIP_01_4, SHIP_01_5, SHIP_01_6, SHROUD_SHELF_02, SHROUD_SHELF_03, SQSAIL_01, SQSAIL_02, STEERING_WHEEL_01 | 1779814 |
| `SHIP_GEN_WOOD_01_bump.dds` | RC | ANCHOR_01, ANCHOR_HOLDER_01, BOWSPRIT_01_A, CAPSTAN_01, CRATE_01, CRATE_02, HATCH_01, HATCH_03, LAMP_01, LAMP_02, LINE_01, MASTTOP_05, MAST_01_A, MAST_02_A, MAST_02_B, MAST_HOLDER_02, PILE_01, PILE_02, PILE_03, PUMP_01, ROPE_01, ROPE_02, ROPE_03, ROPE_HOLDER, ROPE_HOLDER_02, SHIP_01, SHIP_01_1, SHIP_01_2, SHIP_01_3, SHIP_01_4, SHIP_01_5, SHIP_01_6, SHROUD_SHELF_02, SHROUD_SHELF_03 | 4584816 |
| `SHIP_GEN_WOOD_02.dds` | RC | BOWSPRIT_01_A, HATCH_01, HATCH_03, MAST_HOLDER_02, PILE_01, PILE_02, PILE_03, ROPE_HOLDER, ROPE_HOLDER_02, SHIP_01, SHROUD_01, SHROUD_03, SHROUD_10, STEERING_WHEEL_01 | 1924618 |
| `SHIP_GEN_WOOD_02_BUMP.dds,SHIP_GEN_WOOD_02_bump.dds` | RC | BOWSPRIT_01_A, HATCH_01, HATCH_03, MAST_HOLDER_02, PILE_01, PILE_02, PILE_03, ROPE_HOLDER, ROPE_HOLDER_02, SHIP_01 | 1175973 |
| `SHIP_rope_03.dds` | RC | SHROUD_01, SHROUD_03, SHROUD_10 | 36901 |
| `SHIP_Sail_1_2_3dol.dds` | RC | SAIL_01_A | 1672426 |
| `SHIP_SAIL_LM_00.dds` | RC | SAIL_01_A, SQSAIL_01, SQSAIL_02, STAYSAIL_01 | 111385 |
| `SHIP_SIDE_00.dds` | RC | SHIP_01, SHIP_01_1, SHIP_01_2, SHIP_01_3, SHIP_01_4, SHIP_01_5, SHIP_01_6 | 448816 |
| `SHIP_SIDE_00_BUMP.dds` | RC | SHIP_01, SHIP_01_1, SHIP_01_2, SHIP_01_3, SHIP_01_4, SHIP_01_5, SHIP_01_6 | 1267239 |
| `SHIP_SIDE_01.dds` | RC | SHIP_01 | 537264 |
| `SHIP_SIDE_01_BUMP.dds` | RC | SHIP_01 | 1293006 |
| `SHIP_Sqsail_1_2_3.dds` | RC | SQSAIL_01, SQSAIL_02 | 2453050 |
| `SHIP_Staysail_1_2.dds` | RC | STAYSAIL_01 | 2019608 |
| `Zzzz_bump.dds` | RC | LAMP_01, LAMP_02 | 214 |

### 19.2 Skript og kontroller
- `hent_teksturer_2b.ps1` er avledet fra det gjennomgåtte og kjørte 2a-skriptet. Lesing, `CreateNew`, stigardene og PS 5.1-rettelsene er de samme. TW2-delen er fjernet.
- Nytt:
  - antallskontroll (37)
  - kontroll av at hver rad er `Textures\*.dds`
  - kontroll av at det er minst 2 × 48,9 MB ledig
  - egen staging-mappe `RCMusket_staging\skonnert_2b_teksturer`
- **Statisk:** PSScriptAnalyzer med 5.1-profilen gir 0 funn. `.ps1` er UTF-8 med BOM, og `.bat`/manifestet er ASCII/CRLF.
- **Mot arkivmetadata:** alle 37 manifestradene stemmer med den ekte RC-innholdsfortegnelsen (offset, lagret, utpakket, flagg, nøkkel), alle ligger innenfor arkivet, og RC-størrelsen og TOC-hashen er de samme som i 2a.
- **Stand-in-test** (`test_tex_2b.py`), 11/11 består:
  - byte-lik kopi av alle 37
  - ingen ekstra filer (ikke `SHIP_SAIL_DEST`, ikke modeller)
  - riktige hasher
  - ingenting skrevet utenfor staging, og 2a-mappa er urørt
  - skriptet nekter ved ny kjøring, feil antall, rad som ikke er tekstur, feil arkivstørrelse og endret TOC

## 20. Teksturuttrekket – kjørt og kontrollert (23.12)
- Rancor kjørte `hent_teksturer_2b.bat` én gang kl. 13:19, uten STOPP. Det ble kopiert 37 av 37 oppføringer, 46,6 MiB (= 48,9 MB), til `RCMusket_staging\skonnert_2b_teksturer`. Ingen spillfiler er endret.
- **Kontroll** (`fase2b_tex/verify_tex_2b.py` → `verify_tex_2b_result.txt`), **0 avvik**:
  - Staging har nøyaktig de 37 filene, resultatfil og logg.
  - Størrelse og SHA-256 er som i `resultat_2b.tsv`, og feltene er som i manifestet.
  - Alle pakkes ut med zlib til riktig størrelse, og alle har et gyldig DDS-hode.
- **Formater:** 17 DXT1, 17 DXT5, 2 RGB24 og 1 RGB32A. Alle har mip-kart.
- **Ikke-kvadratiske og ikke-2^n bredder:** `CANNON_01`/`cannon_01_BUMP` er 4608×2048 og `SHIP_SQSAIL_1_2_3` er 1408×2048. Om TW2 tegner dem riktig er UKJENT, og det vil vises i første visuelle test. Ved feil kan de skaleres til 4096/2048 og 1024/2048 i en egen kopi.

## 21. Testpakke: skonnerten statisk på RC-øya (fase 2c, klar, ikke installert, 23.12)
Skript og resultater ligger i `tools/rc_ship/fase2c_test/`. Selve wd-ene ligger i arbeidsområdet (`rc_ship_2a/pkg/out/`) og ikke i repoet, fordi de inneholder spillfiler. Spillmappa og live-modden er urørt.

**Innhold** (`build_test_2c.py` → `build_test_2c_result.txt`, `pakke_2c.json`): `ZZ_RCIsland_test9_skonnert_1/2/3.wd`, til sammen 105 filer og 56,6 MB:

| wd | Størrelse | sha256 |
|---|---|---|
| `_1` | 12 894 208 B | bc2823cefc70a35c… |
| `_2` | 22 571 008 B | 91dcae52224af525… |
| `_3` | 21 168 128 B | 270e6d182add79ed… |

- **Modellene:** 50 modeller. 46 er fra `conv/`, og de 4 seilene er fra `cand_seil/`. Alle 116/117 blend-shape-mål er beholdt.
- **Materialfilene:** de 17 `.mtr` fra 2a-uttrekket.
- **Teksturene:** de 37 RC-teksturene fra 2b, pakket ut. `Eq_boat_sail_bump.dds` hentes fra TW2 `Graphics.wd` ved navn.
- **Sektoren:** `Levels\MOD\Map_RC_37_B02.lnd`, laget av øyas aktive sektor (fra `ZZ_RCIsland_test5_crabs.wd`, den siste i sorteringsrekkefølgen) med **83 nye `MID_W`-objekter**: skrog + 82 parter.
  - Matrisen er Rᵀ, posisjonen ligger i rad 3, og skala-feltet er s. Det er samme form som øyas egne objekter.
  - Skipets origo står på (3820, 2160) og cfg z = 0 ligger i havflaten (7,5). Baugen peker mot +y.
  - Plassen ligger 142 enheter øst for land, bunnen er ≤ −31 under hele skroget, og det står ingen øy-objekter i nærheten.
- **Tilbakerulling:** `fjern_test9_skonnert.bat` flytter de 3 wd-ene og test-exe-kopien til `RCMusket_backup\fjernet_test9` og overskriver ingenting.

**Kontroll** (`check_test_2c.py` → `check_test_2c_result.txt`), **0 avvik**:
- **wd-ene:** alle tre leses tilbake, og ingen fil ligger i to av dem.
- **Sektoren:** alt annet er byte-likt med øyas aktive sektor. De 53 typene og 163 objektene er uendret, de 83 nye ligger bakerst, og id-ene er unike.
- **Referanser:** alle 50 modellene finnes i pakken, og alle 38 teksturnavnene finnes i pakken (37) eller i TW2 (1).
- **Plassering:** utstrekningen i verden, regnet fra objektpostene, er lik den kontrollerte sammensettingen (§14.3) pluss posisjonen. Matriseformen gir altså samme skip.
- **Overstyring:** pakken overstyrer 14 stier i de installerte modsene. Bare sektoren er ulik. De 13 andre er byte-like RC-teksturer som allerede ligger i øya-pakkene.
- **Sortering:** alle pakke-wd-ene sorterer etter `ZZ_RCIsland_test5_crabs.wd`.

**Exe:** release-exe-en (installert, 40b1e162…) har verken fillogg eller øy-koblingen. RF14 (`RCMusket_backup\skuddskill_ok\TwoWorlds2_RCMusket_RF14.exe`, 7d710961…, sjekket nå) har begge, og er ellers byte-lik med release (§ exe-kjeden). Testen trenger derfor RF14.

**Bevist statisk:**
- TW2 leser modellene (§17).
- Formater og shadere finnes i TW2 (§14–15).
- Teksturene er komplette og gyldige (§20).
- Sektoren er en byte-lik utvidelse av øyas.
- Plasseringen gir samme skip som sammensettingen.

**Krever den ene visuelle testen:**
1. Om TW2 faktisk tegner skonnerten med riktige teksturer, inkludert de to bredde-teksturene som ikke er 2^n.
2. Om seilene står i grunnform med `lightmap` og `Eq_boat_sail_bump`, og om blend-shapes gir noe synlig.
3. Om speil og orientering ser riktige ut (§15.3).
4. Om vannlinja ved cfg z = 0 ser rimelig ut. Den er ANTATT.
5. Hva reserve-kollisjonen gjør, siden delene ikke har noen `.phx`.
6. Om filloggen viser at modellene og teksturene leses uten «Required key not found» eller «Error inside».

## 22. Første visuelle test (23.12 kl. 13:37, RF14, `jump 7_D03`)
**Rancor:** «ikke kollisjon, flyter ikke i vannet og tau etc flyr i luften». Han sendte 4 skjermbilder: fra siden, fra baugen, fra akter og fra dekket.

**BEVIST i spillet (skjermbilder + `RCMusket\filelog.txt`):**
- **Sektoren:** `Levels\MOD\Map_RC_37_B02.lnd` lastes, og testpakken vinner over `_test5_crabs`.
- **Modellene:** alle 50 skonnertmodeller slås opp og tegnes. Det gjelder skrog, master, mers, rær, vant med jomfruer, seil, bovspryd, galionsfigur, kanoner i portene, lanterner, tønner, kasser, tau og ratt.
- **Teksturene:** 36 av 37 RC-teksturer slås opp, og alle ser riktige ut, også bredde-teksturene som ikke er 2^n (kanon, råseil). `BUILDING_GEN_WINDOWS_NIGHT_ILLUMINATION_01.dds` (plass 3 i lanterneglasset) ble ikke slått opp i denne økta, trolig fordi den bare brukes om natten.
- **`Eq_boat_sail_bump.dds`** slås opp fra TW2, og seilene tegnes med tekstur i grunnform.
- **Orienteringen:** rigg, seil og dekksgods står riktig i forhold til hverandre og skroget, og vantene sprer seg utover mot rekka. Ingenting tyder på speilfeil.
- **Ingen krasj.** Filloggen viser ingen lesestopp.

**Forventet med en statisk testpakke (ikke feil i modellen):**
- **Ingen kollisjon:** det finnes ingen `.phs`/`.phx` for delene. Spillet slo opp 132 kollisjonsfiler forgjeves og falt tilbake til reserve, som ikke ga noen kollisjon. Kollisjon er spor A/B.
- **Flyter ikke:** delene er faste `MID_W`-objekter. Flyting krever båtverten (`CBoat`) og flytepunktene i `.phs` (spor A, §8/§9/§11).

**Tau som henger i lufta – kandidater fra den statiske sammensettingen** (nedre ende og avstand til nærmeste annen geometri):
- `SHROUD_10` (id 33/34, toppvantene ved mersen): nedre ender ved z ≈ 114, **8 enheter** fra alt annet. De henger fritt under mersen, og det passer med bildene fra dekket og siden.
- `STAY_01` (stagen ned mot bovsprydet): nedre ende **12 enheter** fra bovsprydet.
- Til sammenligning ligger `SHROUD_03`/`SHROUD_01` (undervantene) 1 enhet fra vantbenkene og er riktige.
- Årsak: UKJENT. Det kan være rotasjonsrekkefølgen eller fortegnene (§15.3), sokkel-semantikken (cfg-feltet `sokkel`), eller at RC strekker disse tauene i kode. Avvikene gjelder 3 av 83 parter.

## 23. Styrbar skonnert, punkt 1: heltens plass og kameraet (statisk, 23.12)
Valget mellom Teals skip og skonnerten: Teals skip (`DLC_5_SHIP_03_1/3/4/5/8/14/20` i `7_B02`, filloggen 23.12) gir ikke noe enklere. Det vanskelige (helt, kamera, styring, flyting) sitter i båtsystemet og avhenger av størrelsen, ikke av modellen. Rancor valgte å fortsette med RC-skonnerten.

### 23.1 Heltens plass – løses uten exe-endring
- **BEVIST (§8.1):** helten settes hver frame i båtens matrise + lokal (−3, −26, +5), der baugen er +y og z er opp. Konstantene er globale og skal ikke endres.
- **Kalibrering på TW2-båten** (`EQ_BOAT_01.chv`, DLC):
  - Rorpinnen (`Helm_msh`) går fra y −39,8 til −23,1, med senter (0, −34,8).
  - Helten står ved pinnens fremre ende.
  - Skrogpunktene ved (−3, −26) har bunn −9…−2,6, dørk ≈ 3,3 og tofte ≈ 6–6,8.
  - Heltens origo (+5) ligger altså mellom dørk og tofte. Om båtanimasjonen viser helten stående eller sittende, er UKJENT.
- **Skonnerten** (cfg-rammen fra §14.3):
  - Rattet (`WHEEL_01`) går fra y −172 til −160, x −10,6…7,8 og z 32,8–65. Hjulet står på tvers og vender langs skipet.
  - Akterdekket ved rattet ligger på z ≈ 33–35 og stiger mot akter (kasser og tønner står på 35,5).
  - Ståplassen settes til **H = (−1,4, −178, 33,5)**: midt bak rattet, 6 enheter akter for hjulet, med føttene på dekk.
- **Båtens origo blir O = H − (−3, −26, +5) = (1,6, −152, 28,5)** i cfg. Modellen og `.phs`-en bygges med origo der. Ingen andre båter påvirkes.
- **Ekstra gevinst:** rorpunktet er hardkodet til lokal (0, −40, 0) (§3.2). Det havner da på cfg y −192, altså helt akter ved roret (akterenden er −198). Styrekraften virker dermed der et ror sitter.
- **Flytepunktene** (punkt 2): med vannlinja ved cfg z = 0 (bildene i §22 så rimelige ut) får punktene lokal z = **−28,5**, siden likevekten er der punktene ligger i vannflaten (§8.2).
- **ANTATT / UKJENT:**
  - Dekkhøyden 33,5 ± 1,5. Den er målt fra glisne skrogpunkter.
  - Heltens positur fra båtanimasjonen (`BOAT_HELM.chm`, laget for rorpinne) ved et ratt. Det er bare kosmetisk.

### 23.2 Kameraet – trolig ingen endring nødvendig
- **BEVIST** (navn og verdier fra registreringen i `tw2.exe`): båtkameraet bruker `cam.mount.*`, som er felles med hest, pluss `interface.Camera.BoatZoomMax`.
  - `cam.mount.zoom.min/max` = 30 / 68
  - `cam.mount.FOV` = 55
  - `cam.mount.xoff` = −20
  - `interface.Camera.BoatZoomMax` = 100
- **Vurdering (ANTATT):** helten står ved rattet helt akter. Et tredjepersonskamera 30–100 enheter bak helten ligger da bak eller over akterspeilet og ser skipet forover, slik RC gjør det. Det trengs derfor ingen exe-endring for å kunne styre.
- **Valgfritt:** en linje `interface.Camera.BoatZoomMax 450` i modens `.con` gir mulighet til å zoome ut og se hele skipet. Den hever bare grensen og endrer ikke TW2-båtens standardvisning. Avgjøres etter første kjøretest.

### 23.3 Status
Punkt 1 er løst statisk uten exe-endring: origo O = cfg (1,6, −152, 28,5), ståplass H, og rorpunktet akter. Neste er punkt 2: skonnertens `.phs` med RC-kollisjonsbokser og flytepunkter i O-rammen, laget med `phsfile.py`.

## 24. Styrbar skonnert – første testpakke (fase 2d, installert 23.12)
Bygget med `tools/rc_ship/fase2d_kjor/build_kjor.py` og kontrollert med `check_kjor.py` → `check_kjor_result.txt` (**0 avvik**). Installert som nye filer, og ingenting er overskrevet:
- `WDFiles\Mods\ZZ_RCIsland_test9z_kjorbar_1/2/3.wd` (0308bcb7…, 0fe3e128…, 052fd35c…)
- `fjern_test9z_kjorbar.bat`

Hashene er sjekket ved tilbakelesing.

**Innhold:**
- **Modell** `Models\EQ\RC_SKONNERT_01\RC_SKONNERT_01.chv`:
  - Skroget og alle 82 parter er bakt inn i én modell: 177 meshnoder (LOD 0) og 359 610 punkter.
  - Punkter, normaler og tangenter er transformert til båtens modellrom med origo O (§23). Normalene er pakket BGRA med (b − 127,5)/127,5, kontrollert mot geometrien med prikkprodukt 0,95–0,99.
  - Alle noder er skinnet til TW2-båtens ben `Hull` med vekt 1 (52 B/punkt, samme oppsett som TW2s og RCs `_hs`-noder). Shaderne er gjort om til `_hs`-variantene, som alle finnes i TW2.
  - De 28 RC-skrogboksene ligger med som treffbokser (`Box1…28`, slik TW2-båten har dem).
  - **Blend-shape-målene er ikke med i `.chv`:** målpunktene ligger i en annen ramme enn grunnpunktene (y −1…79 mot −95…−13), og kan ikke transformeres sikkert. Den statiske kandidaten beholder dem.
  - Animasjonen er TW2s egen `ANI_EQ_BOAT_01.chm`.
- **Fysikk** `RC_SKONNERT_01.phs`:
  - TW2-båtens `.phs` som mal, med RCs 28 skrogbokser fra `SHIP_01_1…6.phx` omregnet til lokal z-opp-ramme minus O.
  - Massen er 5 851 (250 × volumforhold).
  - 2 flytepunkter etter TW2-båtens proporsjoner, på cfg (−43, −40, 0) og (0, 121,5, 0), lokal z −28,5 = vannlinja.
  - Boksene stemmer med det synlige skroget i lengde og bredde. Bunnen er grunnere (cfg −7,7 mot kjølen −32,6), slik RCs egen kollisjon er.
- **Klasse** `Parameters\ZZ_RCSkonnert.par`: `RC_SKONNERT_01` er en klon av `EQ_BOAT_01` med ny modell. Benfeltene Helm/SailMain/Flag og partiklene (`BOAT_FRONT_*`/`BOAT_BACK_*`) er beholdt.
- **Sektor:** øyas aktive sektor pluss ett `RC_SKONNERT_01`-objekt (flagg 1, tom modell, slik kistene er lagt inn) med origo på (3821,6, 2008, 36), på samme plass som den statiske testen. Pakken sorterer etter `test9_skonnert`, så den statiske skonnerten vises ikke.
- **Teksturer:** de 37 RC-teksturene.

**Ventes avklart av testen:**
1. Om TW2 godtar en `.chv` uten de andre benene i meshnodene, og om skonnerten tegnes.
2. Om helten kan gå om bord, og står ved rattet.
3. Om skipet flyter i riktig høyde og står stabilt med 2 punkter når origo ligger akter.
4. Styring og fart. Kraften er uavhengig av masse.
5. Kameraet.
6. Om det oppstår krasj. Hvis det krasjer, ligger årsaken trolig i punkt 1 eller 3.

## 25. Første kjøretest (23.12.2026, 16:03)

Fremgangsmåte: `TwoWorlds2_RCMusket_RF14.exe`, lagring fra hovedspillet, konsoll `Create RC_SKONNERT_01` ute på vannet
(`jump 7_D03` virker ikke fra hovedspillet fordi sektoren er PotFF).

BEVIST (skjermbilde fra Rancor):
- Klassen spawnes med `Create`, modell og teksturer tegnes, skipet flyter.
- Helten kommer om bord, og spillet viser styrehjelpen ("Turn the rudder left A or right D").
- Kameraet havner bak/over akterenden.

Feil:
1. Havet tegnes ikke i et stort flatt område rundt skroget, og havbunnen synes. Området er større enn skrogets bredde og går
   bak hekken. TW2-båtens 18 Box-noder er tynne plater i dekkshøyde som dekker innsiden av skroget (x ±12.7, z −33.5..38.3,
   mot skroget ±14, −34..41). ANTATT: motoren skjuler vann etter båtens bokser eller avgrensningsboks (OCCWater-mål finnes i
   exe-en). UKJENT: hvilken av dem, før vi har et skjermbilde av hele hullet på avstand.
2. Helten kommer seg ikke ut av seilemodus. UKJENT: hvilken tast som ble prøvd, og om skipet var nær land.
3. Tauene henger fortsatt løst (SHROUD_10, STAY_01, se §22).

## 26. Diagnosepakke for vannhullet (test9zy)

`tools/rc_ship/fase2d_kjor/build_var.py` lager `ZZ_RCIsland_test9zy_varianter.wd` (sha 07fe717a…) med to nye klasser i
`Parameters\ZZ_RCSkonnertVar.par`, begge med samme fysikk som RC_SKONNERT_01:
- `RC_SKONNERT_02`: hele modellen, men uten Box-noder (177 meshnoder, 359 610 punkter, lik 01 minus 28 bokser).
- `RC_SKONNERT_03`: bare skroget (22 meshnoder), med de samme 28 Box-nodene.

Tolkning: mindre hull eller ikke noe hull på 02 betyr at boksene styrer hullet. Et mye mindre hull på 03 enn på 01 betyr
at modellens ytre ramme styrer det. Fjernes med `fjern_test9zy_varianter.bat`.

## 27. Resultat av variant 02, og variant 04 med dekksplater (test9zx)

BEVIST (Rancor, 17:00): med `RC_SKONNERT_02` (ingen Box-noder) ser havet normalt ut rundt skroget, og helten kan gå ut av
styringen. Det var altså de 28 store skrogboksene i .chv som både skjulte vannet og stengte utgangen. Når helten går ut,
faller han rett gjennom dekket og ned i vannet.

Tauavstand målt fra den nedre enden til nærmeste annen del: de fleste ligger på 0,2–3,5, LINES_01/02 har median 6–7,
SHROUD_10 har 8, STAY_01 har 12,8 og fokkseilet (STAYSAIL_01) 23,6. Årsaken er fortsatt UKJENT.

`build_var.py … dekk` lager `RC_SKONNERT_04` (`ZZ_RCIsland_test9zx_dekk.wd`, sha 5440195b…). Den har hele modellen og bare
de 14 RC-boksene der den loddrette aksen er tynn (halv tykkelse < 5): hoveddekket z 9–20, overgangene z 14–28 og
akterdekket z 28–37. Boksene lagres som Box-noder med en orientert barn-node 0xffffff04, slik TW2-båten har dem. Fysikken er
uendret. Spørsmålet testen skal svare på: blir helten stående på dekket når han går ut av styringen?

Merk: wd-hashen endres ved hver ombygging fordi `wd.pack` legger inn klokkeslettet. Innholdet er det samme.

## 28. Utgangspunktet fra båten er sporet

Rancor (18:22): også med variant 04 havner helten i vannet, og det ser ut som han settes ut på et punkt utenfor skroget.

BEVIST statisk: begge funksjonene som tar helten ut av båten (0x52c410, 0x52c490) kaller 0x5287d0 med heltens matrise
(hero+0x28). Den regner ut ny posisjon = posisjon − 50.0 · rad1 (heltens framover-akse), og verdien leses med
`movss xmm0,[0xc90ca8]` på 0x528816. Helten settes altså 50 enheter bak der han står. På skonnerten står han ved rattet på
akterdekket, cfg y −178, og hekken ligger på y −201. Utgangspunktet blir y −228, ute i sjøen. Det gjelder uansett hvilke
bokser modellen har.

`tools/exe_chain/make_exit40.py` lager `TwoWorlds2_RCMusket_RF14_exit40.exe` fra RF14 (sha 2ef9d65b…, 2 byte endret).
Instruksjonen peker nå på en eksisterende −40.0 (0xc95e7c i .rdata), slik at helten settes 40 enheter fram, til cfg y −138
på mellomdekket. 50.0-konstanten selv brukes 44 steder og er ikke endret. Endringen gjelder alle båter, også TW2s egne.
UKJENT: om helten blir stående på dekket (fysikkboksene eller dekksplatene i variant 04) når han settes ut ovenfor det.

## 29. Helten står på dekket; variant 05 får kollisjon rundt dekksutstyret (test9zw)

BEVIST (Rancor, 19:36, exit40-exe): helten settes ut på dekket og kan gå der. Tingene på dekket har ingen kollisjon. Helten
blir ofte drept av fysikken til skipet. UKJENT: i hvilken situasjon det skjer (på dekk mens skipet beveger seg, i vannet når
skroget treffer ham, eller i det han går ut). Mulige innstillinger: `PhysX.char.contact.PushBoat.Mul`,
`PhysX.char.contact.Push.Mul` og `physX.char.contact.Mul` finnes i exe-en; standardverdiene er ikke sporet.

`build_var.py … dekk2` lager `RC_SKONNERT_05` (`ZZ_RCIsland_test9zw_dekk2.wd`, sha 50ee1db5…). Den har de 14 dekksplatene fra
04 og i tillegg 34 akseparallelle bokser rundt fast dekksutstyr: master (nederste 60 enheter), ratt, tønner, kasser, hauger,
kanoner, gangspill, pumpe, luke og tauholdere. To bokser er utelatt fordi de dekker utgangspunktet (cfg −1.4, −138, 33.5):
RACK_02 #32 og PILE_02 #145. Rekkverket har ennå ingen kollisjon, fordi de store skrogboksene skjulte havet (§25–27).
Variant 04 gjenbygd med det nye skriptet gir samme innhold.

## 30. Statisk sporing: PushBoat.Mul (23.12.2026, 20:00)

Disse fire kontaktinnstillingene ligger i .data på 0xd957a0–0xd957ac, med disse standardverdiene:

| Innstilling | Adresse | Standard |
|---|---|---|
| `physX.char.contact.Mul` | 0xd957a0 | 0.15 |
| (navn ikke sporet) | 0xd957a4 | 1.0 |
| `PhysX.char.contact.Push.Mul` | 0xd957a8 | 16 |
| `PhysX.char.contact.PushBoat.Mul` | 0xd957ac | 25 |

0xd957b0 er 0.4, 0xd957b4 er 15.

BEVIST: de brukes i heltens treffrapport (rundt 0xa04fb9–0xa05112). Den kjører bare når treffnormalens z er under 0.8, altså
ved sidekontakt og ikke når helten står oppå noe. Den legger da til en kraft på objektet helten treffer (0x9f6470), og for
båter ganges kraften med 25. Det betyr at helten dytter båten. Innstillingen skader ikke helten og forklarer ikke
dødsfallene. Hvordan helten faktisk dør er fortsatt UKJENT. Mulige forklaringer: skade fra fysikkobjekter som treffer ham,
der skipets masse er 5851 mot 250 for TW2-båten, eller at fysikkboksene i bevegelse klemmer heltens kollisjonskapsel.

## 31. RC_SKONNERT_06: props som tynne skallplater i .phs (kandidat C, ikke testet i spill)

Godkjent av Rancor/ChatGPT 23.12.2026 20:25. Bygd med `build_var.py rc_ship_2a <ut> skall` og kontrollert med
`check_skall.py`; resultatet ligger i `check_skall_result.txt` (14/14 PASS).

- Pakken er `ZZ_RCIsland_test9zv_skall.wd` (sha d8e42d6e…, 7 387 136 B) med `Parameters\ZZ_RCSkonnertSkall.par` og klassen
  `RC_SKONNERT_06`.
- `.chv` er byte-lik `RC_SKONNERT_02.chv` (sha b498f021…) og har ingen Box-noder.
- `.phs` (sha 14af65dd…) består av de 28 boksene fra 02 (uendret) og 24 dekksprops × 5 akseparallelle plater (4 sider og
  topp, halv tykkelse 0,1), til sammen 148 former. Masse, demping, sleep, solver, aktørposisjon og flytepunkter er uendret.
  Listen over props står i `pakke_skall.json` og i doc-tabellen i chatten (master, ratt, tønner, kasser, hauger, kanoner,
  gangspill, pumpe og luke). Nærmeste plate ligger 18,8 enheter fra utgangspunktet.
- Tyngdepunktet flyttes 0,60 (0,00 / 0,58 / 0,13) og tregheten endres −0,09 / −0,71 / −0,19 %. Dette er ANTATT ut fra
  PhysX: .phs har ingen felt for tyngdepunkt eller treghet, så massen antas fordelt etter formvolum med lik tetthet. At
  feltet `one` er tetthet er ikke bevist og brukes ikke.
- Om de 0,2 enhet tykke platene stopper helten, særlig når skipet er i fart, er UKJENT og må bekreftes i spill.
- Pakken inneholder ingen exe-endringer og ingen tau-endringer. Fjernes med `fjern_test9zv_skall.bat`.

## 32. Testresultat for 06 (23.12.2026, 21:00–21:37)

Observert av Rancor med exit40-exe-en:
- Utgang var først mulig etter at han tvang skipet til å stoppe.
- Mye av dekksutstyret hadde kollisjon, men ikke alt.
- **Han gikk på skroget og falt rett ned bak roret (rattet). Det skjedde på samme sted hver gang han prøvde.**
- Han døde senere enn før, men døde etter en stor vertikal dipp i skipet.

Statisk kontroll av .phs i 06 mot den synlige skrogmeshen, gjort med strålesporing av triangler:
- Rutenett på 4 enheter over hele skipet: alt synlig dekk har fysikk innenfor ±0,6.
- Midtlinja bak rattet, målt med 0,25 enheters steg: #20 og #27 overlapper uten sprekk, og gulvet ligger på z 35,1–36,4
  mot synlig 34,9–36,2.
- Transformasjonen er kontrollert mot TW2-båten: lengde og høyde stemmer, og de deler origo.

Konklusjon: det mangler ikke geometri i .phs der han falt. At bevegelse er årsaken, er en HYPOTESE: rattet står om lag
140 enheter bak det bakerste flytepunktet, der dekket beveger seg vertikalt raskest ved stamping.

## 33. Parkert frys, kun for RC_SKONNERT_06 (exe-kandidat, ikke installert)

Flaggene er BEVIST statisk:
- `0x7079c0(1)` kalles ved hvert førerbytte fra SetDriver (0x7aa9c0), og telleren +0x3e4 settes da til 5. For hver
  dynamisk aktør gjøres `raiseActorFlag(1)` (NX_AF_DISABLE_COLLISION) og `raiseBodyFlag(0x7e)` (FROZEN_POS_XYZ og
  FROZEN_ROT_XYZ).
- Når telleren når 0 i båtens tick (0x7abd38), gjør `0x7079c0(0)` dette: `clearActorFlag(1)`, `clearBodyFlag(0x7e)` og
  `wakeUp(1.0)`.

Vtabellen er tolket ut fra mønstre i exe-en: +0x164 kalles med 0x7e/0x80, +0x16c med 0x80 (KINEMATIC) ti ganger, +0x168
med 0x7e. Rekkefølgen i PhysX 2.8 sin NxActor, med én ekstra plass i starten, gir +0x64/+0x68/+0x6c = raise/clear/
readActorFlag, +0x74 = isDynamic og +0x4c = getNbShapes (ANTATT for +0x4c).

`tools/exe_chain/make_parkfrys.py` lager `TwoWorlds2_RCMusket_RF14_exit40_park.exe` (sha 43c01c5f…) fra exit40:
- De 9 bytene på 0x7abd38 erstattes med `call 0xf10000` + 4 nop.
- PARK (112 B) kaller først originalen `0x7079c0(0)`. Uten fører (+0x17c == 0) og med `getNbShapes() == 148` kalles deretter
  `raiseBodyFlag(0x7e)` igjen. Kollisjonen er på, og posisjon og rotasjon forblir frosset.
- Med fører, eller med 19 eller 28 former, er oppførselen uendret. Hvis +0x4c ikke er getNbShapes, blir vakten aldri sann,
  og patchen gjør ingenting.
- Emulert i 6 tilfeller, alle PASS. Bare 108 byte er endret. Resultatet står i `make_parkfrys_result.txt`.

Kjente konsekvenser:
- Utgang mens skipet har fart: SetDriver fryser skipet straks (original oppførsel), og med patchen forblir det frosset, så
  skipet stopper brått. Om PhysX beholder farten mens det er frosset, og gir den tilbake når skipet slippes løs ved neste
  ombordstigning, er UKJENT.
- Frysen slår først inn etter første førerbytte. Et skip som akkurat er spawnet eller lastet, er dynamisk til det.

## 34. Test med parkert frys, og årsaken til fallsonene (statisk)

Observert av Rancor (06 med `exit40_park`, skipet stoppet før utgang):
- Han kan gå ut av styringen, og han blir ikke drept når han står på skipet.
- Han faller fortsatt i to faste soner, begge nær rekka:
  - (1) stripen langs ripa på mellomdekket ved kanonen
  - (2) akterdekket mellom trappekanten og rattet, ved rekka
- Han kan svømme inn under akteren.

Bevegelse er dermed utelukket som årsak til fallene.

Statisk (BEVIST):
- Heltens `NxController::move` (0xa05abc) bruker gruppemasken `[char+0xf0]`. Den inkluderer gruppe 3 i alle karaktertyper
  unntatt 0x4002, så .phs bærer helten.
- Bakke- og helningsstrålen 0xa03fc0 bruker NX_STATIC_SHAPES med gruppemaske 2, og ser derfor ikke skipet.
- `physX.maxshapes` brukes bare i områdespørringer (0x53b3a0, 0x6599f0, 0x7b29f0).
- Rotasjonen leses som rader. Det er kontrollert mot TW2-båtens asymmetriske bokser: 82–173 treff som rader mot 20–71
  transponert.
- RC-skrogveggboksene stikker inn over gangflaten: #14 og #16 med 6,3, #18 med 5,1 og #24 med 3,1 enheter innenfor den
  synlige ripa.

Hovedskroget i RC (SHIP_01.vdf) slutter i akterspeilet SIDE1 på y −157. Akterdekket er et åpent overheng i RC sitt
design, og RC har ingen `SHIP_01.phx`.

## 35. RC_SKONNERT_07: skrogveggene flyttet ut (kandidat, ikke installert)

Bygd med `build_var.py rc_ship_2a <ut> vegg` og kontrollert med `check_vegg.py`; resultatet står i `check_vegg_result.txt`.
Pakken er `ZZ_RCIsland_test9zu_vegg.wd` (sha 85b42ef5…).
- .phs (sha c7f72fb4…): bare `pos` er endret, og bare for #14, #16, #18 og #24, med 6,41 / 6,43 / 5,30 / 3,16 vannrett
  utover. .chv er byte-lik 06.
- Tyngdepunktet flyttes 0,569. Tregheten endres +0,30 / +15,96 / +1,88 %. Begge er ANTATT ut fra PhysX.
- Kontrollen «ingen veggflate over gangflaten» FEILER strengt. Det gjenstår 4 punkter i sone 1 (y −41, 0,1–0,6 innenfor
  ripa) og 8 punkter i sone 2 (y −170, 0,5 innenfor ripa). Det er på samme nivå som prøvesteget på 0,5, mens heltens
  SkinWidth er 1,0. Før endringen var det 1149 og 385 punkter, med inntil 7,1 og 6,5 innenfor ripa.
- Utstikk utenfor den synlige skrogsiden: #14 og #16 øker fra 6,8 til 13,3 og fra 6,3 til 12,8. #18 og #24 øker fra 26,3 til
  31,8 og fra 29,1 til 32,4; de stakk allerede langt ut under akteroverhenget i 06.
