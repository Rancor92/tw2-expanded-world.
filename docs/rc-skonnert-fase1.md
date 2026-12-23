# RC-skonnert i TW2 – fase 1: kartlegging og design (23.12.2026)

Bare analyse. Ingen spillfiler er endret eller installert.

**Merking:** **BEVIST** = lest direkte i fil eller exe (kilde oppgitt). **ANTATT** = sannsynlig ut fra det som er lest, men ikke kontrollert. **UKJENT** = ikke undersøkt eller ikke mulig ennå.

**Kilder:**
- RC: utpakkede arkiver i arbeidsområdet (`/home/claude/rc/x_startup`, `x_update0`, `x_physic`), `game.exe`, og innholdslista for `graphics.wd` (`rc_graphics_liste.txt`, 18 655 filer).
- TW2: `TwoWorlds.par`, `TwoWorldsDLC_PotFF.par`, `x/all_Physx` og `tw2.exe` (c49ca138…, disassembly i `diag/tw2_ins.pkl`).
- Uttrekkene lages med `tools/rc_ship/`-skriptene (se §11). Tabeller: `tools/rc_ship/rc_ship_classes.tsv`, `tools/rc_ship/schooner_parts_by_level.tsv`, `tools/rc_ship/extract_all_parts.txt`.

---

## 0. Hovedkonklusjoner

1. **RC-skonnerten er `SHIPS\SHIP_01`** og ikke SHIP_02. **BEVIST:** I RC `Main.par` (update0) har heltens skonnert `HERO_SHOONER_01` modellen `SHIPS\SHIP_01\SHIP_01.vdf` og oppsettet `Parameters\Ships\Ship_11_2.cfg` (felt 2 og 36). Det gjelder også alle `SHOONER_*`-klassene. SHIP_02 brukes av `S_GALEON_*` (liten galeon, `SmallGaleon.dds`). Ikonet `Schooner.dds` i felt 94 er standardverdien i malen og står på alle klassene, så det sier ingenting.
2. **Skipet er satt sammen av deler i en konfigurasjonsfil, ikke én modell.** **BEVIST:** `Ship_11_2.cfg` = skroget + `part`-linjer (navn, id, forelder, sokkel-id, 4×4-matrise, rotasjon, skala). Hver part er en egen klasse i `Main.par` med modell, skadevarianter og type (felt 36).
3. **RCs skipssystem er motorkode som TW2 ikke har.** **BEVIST** (strenger i RC `game.exe`):
   - klassen `CShip` (`Gameplay\Ship.cpp`, `0xe0aa5c`)
   - kamera `camera.Ship.*` (`0xdf498c`–`0xdf8998`)
   - fysikk-strømming `Ship.CreatePhysicRange`/`DestroyPhysicRangeA` (`0xe0b32c`/`0xe0b310`)
   - skipskanoner, borde-logikk, mannskap, oppgraderinger og tekstursammensetting (`SHIP_DECK_%02d.dds`, `0xe19608`)

   Dette kan ikke flyttes over. **Vi flytter modellene og kollisjonen og bruker TW2s egen båtlogikk.**
4. **Beste vert i TW2 er båtklassen `EQ_BOAT_01_DLC` (PotFF), C++-klassen `CBoat`.** **BEVIST:**
   - par-klassen bruker `EQ\BOAT_01\EQ_BOAT_01.chv?…ANI_EQ_BOAT_01.chm` med navngitte deler `Helm`, `SailMain` og `Flag`
   - RTTI `.?AVCBoat@@` (`0xd81d38`), vtable `0xca437c` med 71 metoder
   - heltens båtpeker er `hero+0x140` (`0x508540`, 44 kallere)
   - lagring via `_LAST_BOAT_POS_` (`0x63578e`)
   - kameraverdiene `interface.Camera.BoatZoomMax`/`AddZOnBoat` (`0xc3b2f3`/`0xc3b32f`)
5. **Kollisjon – viktig korrigering av §0-forutsetningen for skip:** RCs kollisjon for skipsdelene er **ikke** PhysX 3-mesh. Den er **primitiver** (bokser og kapsler) i samme filformat som TW2s `.phx` (magi `9f9966f6`). **BEVIST:** skroget = 28 orienterte bokser i `SHIP_01_1…6.phx`, og mastene er kapsler. TW2-båten er også bygget av primitiver (`EQ_BOAT_01.phs`, 19 former). **For båten som skal kunne styres, er RCs egne skipsprimitiver altså riktig kilde, omregnet til TW2s format.** §0-oppskriften (kokt trekantmesh av synlig LOD-0) brukes for en **statisk** utgave av skipet, for eksempel ved kai eller som vrak, og som kontroll av primitivene.

---

## 1. Asset dependency map – RC SHIP_01 (heltens skonnert)

### 1.1 Klasse og oppsett
| Hva | Verdi | Kilde | Status |
|---|---|---|---|
| Spillerklasse | `HERO_SHOONER_01` (også `_02`, `_03`, `_01_1`) | `Main.par` obj 1564 osv. | BEVIST |
| Skrogmodell | `SHIPS\SHIP_01\SHIP_01.vdf` (272 766 B) | felt 2 og innholdslista | BEVIST |
| Oppsett | `Parameters\Ships\Ship_11_2.cfg` (288 linjer, 286 parts) | felt 36, `x_startup` | BEVIST |
| Kameralinje i cfg | `cameras -2.885 -10.876 29.169  2.885 -10.876 29.169  0 75.757 27.760` | cfg linje 2 | BEVIST at den finnes. ANTATT: tre kameraposisjoner (venstre/høyre bredside, akter) |
| Skipstallene | felt 44=24, 45=6, 46=35, 47=200, 48=2200, 49=14, 51=8.5, 52=30 | `Main.par` | BEVIST verdier. UKJENT hva de betyr (ANTATT: 44/45 lengde/bredde i meter) |
| Lyder | `SHIP_CREAK`, `SHIP_KEEL_WATER_2_LOOP`, `SHIP_COLLISION_SHIP`, `STERRIN_WHEEL`, `SAILS_FLAP` | felt 53–57 | BEVIST (navn i RCs lydbank) |
| Partikler | `SPLASH1`/`SPLASH2`, `SHIP\AimingSide[0-4].prt` | felt 87, 88, 90 | BEVIST |

### 1.2 Deler i `Ship_11_2.cfg`
Formatet er `part NAVN id forelder sokkel null M11…M44 rx ry rz skala`. **BEVIST:** linjene. **ANTATT:** at `sokkel` er en navngitt eller nummerert knute i `SHIP_01.vdf`. Det kan sjekkes når vdf-en er hentet ut.

Fila har tre blokker, delt der `BOWSPRIT_01_A` gjentas: 35, 41 og 210 parts. **ANTATT:** blokk 1–3 er riggnivåene, og blokk 3 har også skrog, kanoner og dekor (oppgraderinger, se `ship.SetMastUpg`/`SetCannonCountUpg` i exe `0xe19dd4`/`0xe19da8`).

Deltyper (felt 36 i `Main.par`, **BEVIST** verdier, **ANTATT** betydning):
| Type | Eksempler | Modell | Fysisk/dekor |
|---|---|---|---|
| 1 | SHIP_01_1…6 (skrogseksjoner), FLAG_01, GALION_01–09, CABSTAN_01, STAY_* | `SHIPS\SHIP_01\SHIP_01_n.vdf` + `_D1/_D2/_D3` (felt 47–49) | skrog = fysisk. Flagg og galionsfigur = dekor |
| 2 | MAST_01_A/B/C, MAST_02_A/B/C, BOWSPRIT_01_A, TOP_05 | `SHIPS\MASTS\…`, `SHIPS\TOPS\MASTTOP_05.vdf`. Skadebiter i felt 51/52 (`MAST_01_A_D1…D6`) | fysisk (kapsel) |
| 4 | CANNON_01/03/05 (14 av hver) | `SHIPS\CANNONS\CANNON_0n.vdf`. Lyd `CANNON_SHOOT_01` (felt 56) | fysisk (liten) og kanonsokkel |
| 5 / 8 | SAIL_01–03 (`STAYSAIL_0n.vdf`), SAIL_01_A, SQSAIL_01/02 | seil-vdf og `_CNS`-varianter | **dekor, gjennomsiktig. Ingen kollisjon** |
| 9 / 11 | CREW_CANNON_*, CREW_LINES_*, CREW_WHEEL_104 osv. | `PRESETS\CREW_nn.cmp?SHIPS\CREW_…\ANI_….chm` | animerte mannskapsfigurer. Kuttes i fase 2–3 |
| 10 | LINES_01–03, RACK_01/02 (`ROPE_HOLDER*.vdf`) | tau | dekor. Ingen kollisjon |
| 12 | WHEEL_01 | `SHIPS\STEERING_WHEEL\STEERING_WHEEL_01.vdf` (717 678 B) | dekor eller liten boks. Kan animeres som TW2s `Helm` |

Full liste per nivå med antall og skademodeller står i `tools/rc_ship/schooner_parts_by_level.tsv`.

### 1.3 Filer som trengs fra RC
- **BEVIST:** 103 modell- og materialfiler, 31 182 875 byte, alle finnes i `graphics.wd` (`tools/rc_ship/extract_all_parts.txt`). Det er skrog, seksjoner, skadevarianter, master, seil, tau, kanoner, dekor og alle `.mtr`.
- **UKJENT:** teksturene. Navnene står i vdf/mtr og kan først leses når filene er hentet ut (andre runde, samme metode som øya).
- **ANTATT:** dynamiske tekstursett (`SHIP_SIDE_%02d`, `SHIP_DECK_%02d`, `SHIP_SAIL_LM_%02d`, `SHIP_RIG_%02d`, `SHIP_FLAG_%02d`, exe `0xe19608`–`0xe19bb0`) settes av RC-koden ved kjøring. Da må vi velge og bake ett fast sett.
- **LOD:** ingen egne LOD-filer for skip i `_LOD`-mappa. **ANTATT:** LOD ligger inne i vdf-ene (`Ship.LOD1MaxDist`, `Ship.ForcedLOD` i exe `0xe0b2e4`/`0xe0b234`). Kollisjon og bake-steget skal bruke LOD-0.

### 1.4 RC-kollisjon for skipet (fysiske deler)
| Fil (`x_physic/Physic/SHIPS/…`) | Innhold | Status |
|---|---|---|
| `SHIP_01/SHIP_01_1…6.phx` (+ `_D1–_D3`) | 7+7+2+2+5+5 = **28 bokser** (Type 2, med barn `0xffffff04` som har SelfMatrix/ParentMatrix/TMin/TMax). Navn `SHIP_01_n|BVC_BVsK|BVC_BV_CUBEm` | BEVIST (lest med `twx.tree`) |
| `MASTS/MAST_0x_*.phx` | 1 kapsel (A). B/C: kapsel + boks | BEVIST |
| `MASTS/BOWSPRIT_01_A.phx` | 2 bokser + 1 kapsel | BEVIST |
| `STEERING_WHEEL_01.PHX` | 4 bokser | BEVIST |
| `SAIL_01_A.phx`, `SQSAIL_01.phx` | 1 boks hver | BEVIST. **Forkastes:** seil skal ikke ha kollisjon |
| `CANNONS/CANNON_0n.phx` | små former (`CANON|…|CUBE`) | BEVIST at de finnes. Ikke nødvendig i fase 2 |

---

## 2. Kontroll og input i RC (det TW2 ikke har)
**BEVIST** (strenger i RC `game.exe`, full liste lokalt i `/home/claude/ship/rc_exe_ship_strings.txt`, ikke i repoet):
- **Tastene:** `ShipMoveForward/Back/Left/Right`, `ShipFireLeft/Right/Front`, `ShipCannonAngleUp/Down`, `ShipSelectAmmo0–3`, `ShipCamera0–3`, `ShipAim*`, `ShipStatus` (`0xdfa50c`–`0xdfa8ac`).
- **Hendelser:** `SHIP_TURN`, `SHIP_SAIL`, `SHIP_START`, `SHIP_FIRE_CANNONS`, `SHIP_FIRE_FORWARD_CANNONS`, `SHIP_AMMO_*`, `SHIP_CAMERA_CHANGE/TURN`, `SHIP_BOARDING`, `BOARD_SHIP` (`0xe020c8`–`0xe02dfc`).
- **Seil og styring:** `SetShipSailsWindAngle`, `SetShipSailsBend`, `Ship.SteerMul`, `Ship.MinTurnSpeed`, `shipDragMul`, `shipSterPhiMul`, `ship.SailTurnMod`, `shipMaxVel`.
- **Skade og tilstand:** `ship.SetState`, `shipSetHP`, `shipFixSails`/`FixHull`, `Ship.Burning*`, skrog/seil/mannskap-HP-søyler (`ProgressShip*`).
- **AI og script:** `StepShipsAI`, `Ship.MoveAIShip`, `sea_events_2.txt`. Ingen skips-AI i `AI/` eller i `Machines/`. **BEVIST** ved mappelisting. Det betyr at AI-en er i kode.
- **Boarding:** `Ship.CreateBoardingFighters`, `BOARDING_*_SOLDIER/OFFICER`-klasser, `shipAngleForBoarding`.

**Konklusjon:** ingenting av dette kan brukes direkte i TW2. Fase 2–3 bruker TW2-båtens styring, der helten styrer med vanlig bevegelse og har auto-seil. Kanoner og boarding er egne senere prosjekter (§8).

## 3. Kamera
- **RC, BEVIST:** eget skipskamera i kode, `camera.Ship.*`: OffsetX/Z, Min/Max/DefAngleB, MaxZoom, FOV, kollisjonsverdier og demping. Verdier i `autoexecCommon.con`: `camera.Ship.OffsetZ 25.0`, `MaxZoom 20`. I `autoexecGame.con`: `camera.ship.CollisionZOverWater 100`. Kanonvinkelgrenser: `camera.ShipLeftRightCannonAngleLimit*`, `ShipFrontCannonAngleLimit*`. Cfg-linja `cameras` gir posisjonene per skip. Ingen kamerasekvenser for skip i `CameraTracks` (473 filer, ingen med «ship», «boat» eller «board»).
- **TW2, BEVIST:** båten bruker vanlig tredjepersonskamera med `interface.Camera.BoatZoomMax` og `interface.Camera.AddZOnBoat` (registrert ved `0xc3b2f3`/`0xc3b32f`, verdiene ligger ved `0xd71788`).
- **Plan:** ikke flytte RC-kameraet. Øke `BoatZoomMax`/`AddZOnBoat` for skonnerten. **ANTATT:** de er globale konsollverdier som kan settes i vår `autoexecGameZZ_RCMusket.con` eller byttes når helten går om bord. **UKJENT:** om de gjelder alle båter (sannsynlig) – må leses i koden før vi bestemmer.

## 4. Avhengigheter som mangler i TW2
| Område | Hva RC bruker | I TW2 | Plan |
|---|---|---|---|
| Modellformat | statiske vdf-deler på sokler | båten er **skinnet `.chv` + `.chm`-animasjon** med bein `Helm`/`SailMain`/`Flag` | Bake skrog og valgte parts til **én** modell. Seilet festes til `SailMain`, rattet til `Helm` og flagget til `Flag`. Eksisterende verktøy: musket-chv i `twx/recipes/models.py` (`to_crossbow_chv`) |
| Skyggeleggere | RC-skyggeleggere | ukjente skyggeleggere tegnes flatt | `fix_shaders` + `SHADER_MAP` (§0 B2). Nye skyggeleggere i skipsfilene må kartlegges (UKJENT før uttrekk) |
| Teksturer | dynamiske sett (§1.3) | faste teksturer | bake ett sett |
| Animasjon | seil bøyes av kode, mannskap .chm | TW2-båtens .chm har områder for seil og ror (felt 40–53: 1160–1359, 400–759, 780–1139, 20–379) | ANTATT: lage en ny chm med samme bildeområder for skonnertens bein. Mannskap kuttes |
| Fysikk | RC-primitiver per part, RC-skipsfysikk i kode | `CBoat` (arver `CPassive`, vtable deler `0x70a940`) + `.phs`-aktør | regne om RC-primitivene til TW2-båtens `.phs`-format (§6) |
| Partikler | SPLASH*, EXPL_MAST, brann (`SHIP_01_FL_D`) | TW2-båten har `BOAT_FRONT/BACK_SLOW/FAST` (`TwoWorlds.par`) | bruke TW2s egne. RC-partikler senere ved behov |
| Lyder | SHIP_CREAK, kjøl, ratt, seil | PotFF: `SND_BOAT_SAIL`, `SND_BOAT_PUSH`, `SNDSET_BOAT_DLC` | TW2s egne først. RC-lyder kan senere inn i vår lydbank som musketten |
| Script/AI | CShip-kode | ingen | ikke aktuelt i fase 2–3 |

## 5. TW2-vert og kobling
### 5.1 Kandidater (BEVIST fra par)
| Klasse | Fil | Forskjell |
|---|---|---|
| `EQ_BOAT_01` | TwoWorlds.par | grunnspillet. Objektreferanser 5051–5054 |
| `EQ_BOAT_01_LOCKED` | TwoWorlds.par | felt 27 = 1 (låst) |
| `EQ_BOAT_01_DLC` | PotFF.par | felt 4 = 501. Referanser 2198–2201 |
| `EQ_BOAT_01_LOCKED_DLC` | PotFF.par | låst DLC-variant |

**Anbefalt vert: `EQ_BOAT_01_DLC`.** Øyene våre ligger i PotFF, og den bruker PotFF-lydsettet.

**Kobling uten å ødelegge noe:** lag en **ny** par-klasse, `EQ_BOAT_RC_SCHOONER`, som er en kopi av `EQ_BOAT_01_DLC` med ny modellsti. Det samme mønsteret ble brukt for musketter og krabber i vår `ZZ_RCMusket.par`/`ZZ_RCCrab.par`. Så byttes klassenavnet i **én** båtplassering i én PotFF-sektor. Lnd-verktøyet (`re/lndconv.py`, `diag/objdiff.py`) kan gjøre det og kontrollere at bare den posten er endret.

- **Fordel:** alle andre båter, styringen, auto-seilet (`hero.UseAutoSail`, `MaxMaxAutoSailDistance 2000` i `autoexecGameDLC1.con`) og lagringen (`_LAST_BOAT_POS_`) er uendret.
- **ANTATT:** båten lagres med klassenavnet. En lagring med skonnerten kan da ikke lastes uten modden. Det er normalt for mods, men må stå i beskrivelsen.

### 5.2 Det vi ikke vet om CBoat (UKJENT, må leses før bygging)
- Hvor helten står og hvordan han festes. Det er sannsynligvis et bein eller en dummy i båt-chv-en, eller en fast offset i `CBoat`. Båtens egne metoder ligger i `0x7a8d60`–`0x7ad5d0`, og de største er `0x7ab800`, `0x7aae40`, `0x7aa8a0` og `0x7ab0a0`.
- Hvordan fremdrift og styring regnes: kraft på PhysX-aktøren fra seil og vind eller kinematisk flytting? `boat.sailarea`/`longvelmax`/`sailspeed` står i `autoexecGame.con`, men **ingen av navnene finnes i tw2.exe eller PhysX-DLL-ene** (BEVIST ved søk). Det er sannsynligvis gamle, ubrukte innstillinger.
- Om båtens størrelse er hardkodet, for eksempel avstand for på- og avstigning, grunt vann eller dokker.

### 5.3 Størrelse
- **BEVIST:** TW2-båtens største skrogboks har halvmål 7.86 × 1.07 × 28.84 (≈ 58 enheter lang), og masten er ≈ 60 enheter høy (`EQ_BOAT_01.phs`).
- **BEVIST:** skonnertens deler ligger fra bovspryd y = +107.3 til akter y = −141.6 (cfg), altså ≈ 250 enheter.
- **ANTATT:** RC og TW2 har samme enhet (≈ 10 cm). Det støttes av øya-importen, der skala 1 ga riktig kollisjon.
- Skonnerten blir altså ≈ **4,3 ganger lengre** enn TW2-båten. **Risiko:** elver, viker og kaier i PotFF er laget for den lille båten. **Rancor må bestemme:** full størrelse (bare åpent hav) eller nedskalert.

## 6. Kollisjonsplan (topp prioritet)
### 6.1 To utgaver
| Utgave | Brukes til | Kollisjon |
|---|---|---|
| **A. Båten som styres** (CBoat) | seiling | **primitiver** i TW2-båtens `.phs`-format. Kilde: RCs 28 skrogbokser + mastekapsler, regnet om. **ANTATT:** PhysX 2.8 tillater ikke trekantmesh på dynamiske aktører, og TW2-båten bruker selv bare primitiver (BEVIST) |
| **B. Statisk skip** (kai, vrak, dekor) | å stå og gå på | **§0-oppskriften uendret:** kok synlig LOD-0 for skrog, dekk, master og rekker med TW2s `PhysXCooking.dll` i verdensakser, NumFaces = indekser, riktige verdityper og én `@S.SS` per skala |

### 6.2 Hva som skal ha kollisjon (begge utgaver)
- **Ja:** skrogseksjonene SHIP_01_1–6, dekk (er inne i skrogmodellen, ANTATT), master/bovspryd/mastetopper, ratt (A: liten boks eller ingen), luker, gangspill, kanoner (bare B), tønner og kasser (bare B).
- **Nei:**
  - seil: SAIL_*, SQSAIL_*, STAYSAIL_*, `_CNS`. RCs seilbokser forkastes
  - tau, vant og stag: LINES, RACK/ROPE_HOLDER, SHROUD, STAY, ROPE
  - flagg, lamper og galionsfigur
  - mannskap
  - alt med gjennomsiktig skyggelegger (`SEE_THROUGH`)
- **Forkastes fra RC:** alle seilbokser og `_D1–_D3`-skadekollisjonene (skade finnes ikke i TW2-verten). **ANTATT:** kanonformene er unødvendige i A.

### 6.3 Omregning av RC-primitiver → TW2 (utgave A)
1. Les hver RC-boks: halvmål = TMax fra barnenoden (TMin = −TMax). Orientering og posisjon = SelfMatrix · ParentMatrix⁻¹, samme regel som §3 i prosedyren. **ANTATT** at regelen gjelder primitiver også. Advarsel fra §7: en RC-boks i *nivå*-kollisjon er en enhetskube strukket av matrisen. Det må sjekkes for skipsfilene om skalaen ligger i matrisen eller i TMax.
2. Akser: (x,y,z) → (−x, z, y) som for mesh. **ANTATT** for primitiver; verifiseres i 6.4.
3. Plasser delenes former med cfg-matrisen og cfg-skalaen (kolonne 6–21 og siste kolonne) til skrogets koordinater. Skala ≠ 1 må bakes inn i halvmålene, fordi TW2 ganger bokser med skala, men vi lager én samlet fil.
4. Skriv TW2-båtens `.phs`-format: kopier oppsettet i `EQ_BOAT_01.phs`, der 19 former ligger med 0x58 byte mellom seg (kind 3, −1.0, 0, halvmål). **UKJENT:** formattypen for kapsel og masse/tetthet (`250.0` ved offset ~0x5a). Formatet må dekodes fullt (`0x5c3a00` laster `.phs` først, prosedyren §2) før vi skriver noe.
5. Masse og tyngdepunkt: start med TW2-båtens verdier, skalert. **UKJENT** hvordan CBoat bruker dem.

### 6.4 Statiske kontroller før noen spilltest
1. **Primitiver mot synlig modell (A):** hjørnene i hver omregnede boks skal ligge innenfor skrogets synlige omriss pluss en liten margin. Skrogets synlige AABB skal dekkes. Ingen boks over vannlinja høyere enn rekka.
2. **Akseprøve:** gjør samme omregning på TW2s egne `2_ALTAR_05.phx` (6 bokser, Type 2, BEVIST) og sammenlign med altermodellen. Det bekrefter regelen for primitiver uten spilltest, slik `verify_ref.py` gjorde for mesh.
3. **Kokt mesh (B):** hele `verify_candidate.py`-settet fra §0 C7.
4. **Format:** les filene tilbake. Verditypene skal være like TW2s (prosedyren §3), og `.phs` skal ha samme lengde og feltrekkefølge som `EQ_BOAT_01.phs` når samme former skrives inn igjen (rundtur byte for byte).
5. **Filelog-bevis (test-exe med FILELOG):** for den nye klassen skal loggen vise `Models\…\EQ_BOAT_RC_SCHOONER….phs`. Rett etter skal det **ikke** komme et oppslag av reservefila. For utgave B: `X.phs` → `X@S.SS.phx` uten `X.phx` etterpå (§0 C8).

## 7. Kamera- og kontrollplan
- **Fase 2–3:** TW2-båtens styring uendret. Helten går om bord og styrer som før, og auto-seilet virker.
- Kamera: juster `BoatZoomMax`/`AddZOnBoat` når kodelesingen (5.2) viser om de gjelder alle båter. Hvis de er globale, finn en løsning per klasse (liten exe-endring) før vi bruker dem.
- Animasjon: rattet følger `Helm`, seilet `SailMain`, flagget `Flag`. Bildeområdene kopieres fra TW2-båten.

## 8. Kanoner senere (bare plan)
- **Sokler, BEVIST:** cfg gir kanonene med sokkel-id og matrise. CANNON_01/03/05 står 14 ganger hver i fila (ANTATT: per oppgraderingsnivå). Par-feltene 41–45 for CANNON_01 er 129/288/129/288/170. ANTATT: yaw- og elevasjonsgrenser og rekkevidde. Lyd `CANNON_SHOOT_01`.
- **Ammunisjon, BEVIST navn:** `cannonballs`, `eShotShipBalls/Chains/Grapes`, `SHIP_AMMO_BALLS/CHAINBALLS`, siktepartikler `SHIP\AimingSide[0-4].prt`, `CANNON_AIM`/`CANNON_AIM_FAR`.
- **Plan i TW2:** bruke det vi har bygget for musketten. Eget prosjektil (som `MIS_BULLET_02`), skuddfunksjon via exe-krok, munningsflamme som `musket_shot.prt`, og lading med nedkjøling i stedet for animasjon. Sikte med ballista-logikk (Rancors idé) eller fast bredside. Fyr venstre/høyre med egne taster.
- **AI og nettverk:** ikke relevant i første omgang. TW2-båter har ingen AI. Co-op er utenfor rekkevidde.

## 9. Risikoer og ukjente
1. **Størrelsen** (4,3×) mot TW2s farvann, kaier og påstigning. Rancor må velge.
2. **CBoat-internals:** feste av helten, fremdrift og hardkodede mål (UKJENT, 5.2).
3. **`.phs`-formatet** er ikke dekodet fullt (6.3 punkt 4).
4. **RC-primitivenes matrise og skala** (6.3 punkt 1–2).
5. **Bake-steget** fra flere vdf-deler til én chv med bein: skinning, materialer og LOD-0. Musketten viser at vdf → chv virker for små modeller. Skipet er mye større, så grensen på 20 000 punkter per bit må brukes for rendering også (UKJENT om TW2 har en slik grense).
6. **Teksturer og skyggeleggere** fra RCs dynamiske system (§1.3).
7. **Ytelse:** skipet er mange MB med geometri. TW2-båten er liten.
8. **Lagring:** en lagret skonnert krever modden (5.1).
9. **Strømming og frysing** (fra props-sporet, §19): `CBoat` arver `CPassive`, som fryser dynamiske aktører utenfor rutene som er aktive. Det gjelder TW2-båten også, men den virker. **ANTATT** ikke et problem så lenge vi bruker samme klasse.

## 10. Minimal faseplan med stoppunkter
| Fase | Innhold | Stoppunkt |
|---|---|---|
| **1** (denne) | kartlegging og design | ✅ Rancor godkjenner retning, vert og størrelse |
| **2a** | hente 103 RC-filer + TW2-båtens chv/chm/phs (§11). Lese sokler, teksturer, skyggeleggere og LOD | offline-rapport. Ingen spillfiler endret |
| **2b** | dekode `.phs`, lese CBoat (feste, fremdrift, kamera). Akseprøve på `2_ALTAR_05` | alle UKJENT i 5.2 og 6.3 avklart eller merket |
| **3** | bygge visuell skonnert (én chv) + `.phs` fra RC-primitiver + ny par-klasse + én båtplassering byttet. Alle kontroller i 6.4 | statiske kontroller grønne → **første spilltest:** gå om bord, seil, kollisjon mot land og kai |
| **4** | statisk utgave B med kokt mesh (§0) til kai og vrak | filelog-bevis + kontroller |
| **5** | kanoner (§8) | egen design og godkjenning |

## 11. Det jeg trenger (ingenting av dette er gjort ennå)
- **RC:** de 103 filene i `tools/rc_ship/extract_all_parts.txt` fra `Vendetta - curse of Raven's Cry\wdfiles\graphics.wd`. Samme metode som `hent_rc` (bat + ps1 som kopierer byteområder). Deretter en andre runde for teksturene som vdf/mtr peker på.
- **TW2:** `Models\EQ\BOAT_01\EQ_BOAT_01.chv`, `ANI_EQ_BOAT_01.chm` og teksturene deres fra TW2s arkiver. `EQ_BOAT_01.phs` har vi allerede.
- **Rancors valg:** størrelse (full/nedskalert), hvilket riggnivå (1, 2 eller 3) som skal vises, og hvilken båtplassering i PotFF som skal byttes ut.
