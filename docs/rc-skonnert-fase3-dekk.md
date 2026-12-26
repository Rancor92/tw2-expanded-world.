# RC-skonnert fase 3: DEKK – egen kokt kollisjonsaktør når skipet er parkert

Spor 1 (valgt 24.12): én kokt trianglemesh i en egen kinematisk PhysX-aktør. Skrogets .phs (variant 06) og flytefysikken
er urørt. Kandidat: `TwoWorlds2_RCMusket_RF14_exit40_dekk.exe`
(sha256 `72859aa35184d8e0302e728e3c6b5f7addb927009f0dda4b963dc2a209ef9fc1`), bygd på `..._exit40_park.exe` (`43c01c5f…`).

## 1. Kollisjonsmeshen (`tools/rc_ship/fase3_dekk/build_dekkmesh.py`)
- Kilde: de synlige LOD 0-trekantene i samme plassering som RC_SKONNERT_02/06, i .phs-lokal ramme (cfg − O).
  Aksene RC → cfg via AM, uten vindingsflipp (samme praksis som TW2s egne kokte .phx, `rc_island/island/assets.py`).
- **Med som mesh** (forenklet med målt avvik): skrog `SHIP_01`, `SHIP_01_1–6`, `GALION_01`, `HATCH_01/03`, mastene
  `MAST_01_A`/`MAST_02_A` opp til cfg z 75.
- **Med som konvekse skall** per forekomst, delt til utstikket er ≤ 2,5 der det lar seg gjøre: tønner, kasser, hauger, kanoner,
  gangspill, pumpe, mastefot, anker og ankerholder, nagleskinner, røstjern, rattstativ og ratt.
- **Ute** (aldri usynlige vegger): `BOWSPRIT`, `MAST_02_B`, `TOP`, `SQSAIL`, `SAIL`, `SHROUD`, `LINES`, `STAY`, `FLAG`,
  `LAMP`, `ROPE`, rattlinene `ster_lina` og `RopeB_skn`.
- **Resultat:** 16 965 hjørner og 32 559 trekanter. Kokt med NVIDIAs egen PhysXCooking.dll (2.8.3) i emulator:
  806 895 byte, sha256 `f4352d14…`.
- **Kontroller** (fullt tall i `dekk_mesh_rapport.json`):
  - Gangflater: 27 151 loddrette stråler.
    - Bare 1 stråle har synlig flate uten kollisjon (ved ankeret, x 44, y 88).
    - Der toppen er skrog eller dekk: median avvik 0. Bare 18 stråler ligger mer enn 1 lavere enn det synlige.
    - De 1 688 som ligger høyere, ligger innenfor fotavtrykket til propskall (hauger, kanoner, mastefot), høyst 6,7 til siden.
  - Toppflatenes normaler peker opp (+1,0). Skallene har samme vinding.
  - Forenkling, p99,9-avvik: mastene 1,3 / 1,0, galionen 0,5.
  - Største utstikk for skallene: mastefot 4,7, ratt 3,7, hauger opptil 3,5, ellers ≤ 3,1.
  - Rigg: ingen utelatt del er med. Største avstand fra kollisjon til medtatt synlig geometri er 5,6; 49 av 227 913 prøver er over 3.

## 2. Exe-patchen (`tools/exe_chain/make_dekk.py`, emulering `dekk_emu.py`, logg `make_dekk_result.txt`)
Ny seksjon `.dekk` på VA 0xf1c000 (RWX). Den inneholder kode (2 251 byte), descriptorer, NxStream, en tabell for 8 skip og
den kokte meshen.

| Krok | Sted | Gjør |
|---|---|---|
| H1 | 0x7aaa0d SetDriver | dekket AV og skrogformene tilbake, så original frys |
| H3 | 0x7ab227 vt[12] | som H1 |
| H2 | 0x7abd38 tick ved teller 0 (erstatter PARK) | **Med fører:** dekket AV og original 0x7079c0(0). **Uten fører og RC-skrog:** skroget får kollisjon PÅ og blir frosset, så PARK_ON. Ellers den gamle PARK |
| H4 | CBoat vt[67] (0xca4488) | etter teleport (0x70bbe0) kopieres posen til dekket på nytt |
| R | 0x5c7a8a i 0x5c7a80 | dekket frigjøres og innslaget slettes, før TW2 frigjør skroget |
| G1/G2/G3 | 0x707a46, 0x70977b, 0x4fde47 | de tre stedene som gjør `clearBodyFlag(0x7e)`: hoppes over for et parkert RC-skrog med dekket på |
| GS | 0x7097db, 0x70984f | `setGroup(3/2)` fra 0x7096a0 på et parkert skrog huskes; formene beholder 14 |
| V | 0x7abd4d hver tick | hvis skrogposen avviker fra den lagrede posen: dekket AV (fail-closed for A1) |

**PARK_ON**, i denne rekkefølgen:
1. `0x414050`: ingen simulering pågår.
2. Innslag i tabellen.
3. Sjekk at skroget er frosset (alle seks bitene 0x02–0x40).
4. Opprett dekket ved behov:
   - `createTriangleMesh` fra minnestrømmen, én gang
   - `createActor` med kollisjonen AV
   - aktørgruppe, userData, form-userData og materiale arves fra skroget
   - navnemerke `RC_DEKK`
5. Les skrogposen og sett dekkets pose.
6. Lagre formgruppene og sett skroget til gruppe 14.
7. **Til sist:** dekkets kollisjon PÅ.

**Fail-closed:** ingen SDK, `createTriangleMesh` eller `createActor` gir NULL, full tabell, ≠ 148 former, ≠ 1 aktør, eller skroget
er ikke frosset. Da lages ikke noe dekk, og skroget oppfører seg som i exit40_park. Tabellinnslag verifiseres mot
`scene->getActors()` og navnemerket før dekket brukes. Døde pekere blir aldri dereferert.

**Antakelser:**

| | Påstand | Håndtering |
|---|---|---|
| A1 | Et frosset skrog står helt stille | vakt V; i tillegg den bevisste rekkefølgen |
| A2 | Mesh på en kinematisk aktør fungerer | Fail-closed: NULL gir intet dekk. Mesh-former (debris) og dynamiske former (båten) virker allerede hver for seg i spillet. Kombinasjonen testes i spill |
| A3 | Minnestrømmen er riktig | Lukket: egen NxStream, emulert byte for byte over hele meshen |
| A4 | Kontaktrutinen 0xa015d0 tåler dekket | Dekket arver skrogets `userData`, aktørgruppe og form-userData, slik at TW2s kontakt- og trefferkode ser det som skroget |

**Emulering:** 74/74 PASS, med hele den patchede exe-en lastet. Ekte TW2-kode kjøres i: SetDriver, 0x7079c0, PARK, 0x414050 og 0x5c7a80.
Scenarier:
- exit, parkering og ombordstigning, med rekkefølgebevis
- teleport
- lasting med foreldet innslag
- fjerning og strømming
- scenenedriving (ABA)
- to skip
- TW2-båt
- feilveier
- full tabell
- minnestrømmen

## 3. Spilltest (samlet, én økt)
Se rapporten 24.12, avsnittet «Spilltest for Rancor».

## 4. Løst 24.12: fallene skyldtes en sektorgrense, ikke kollisjonen
- **Kollisjonsdump** (`make_dump.py`, `skip_dump.bin`): alle 148 former i spillet er identiske med modellen (lokal pose = Rᵀ, posisjon og
  halvmål stemmer), gruppe 0, kollisjon på. Kollisjonen var hele tiden riktig.
- **Heltlogg** (`helt_logg.bin`, etter kontrollerens move 0xa05abe): helten sto støtt (kollisjonsflagg 4 = bakke) bak roret; idet
  x passerte **5120,0** ble kontrollerens x satt til **0,0** (5120,3 → 0,0, y uendret), og helten falt i vannet. Skipet lå ved x ≈ 5102–5115.
- Testen var i **hovedspillet ved Alsorna**, ikke på RC-testøya. Koordinatene er sektorlokale: exe-en klemmer posisjoner til [0, 5120]
  (`0x4e9174`, konstant 5120.0 på `0xc8d698`), og høydekartet er 512×512. BEVIST: helten byttet til nabosektorens ramme, skipet ble
  liggende i den gamle sektoren. ANTATT: samme skjer ved alle fire sektorkanter (x/y = 0 og 5120).
- **Bekreftet:** skipet parkert ved x ≈ 3863 (stranda) – helten falt ikke.
- Derfor ga alle variantene (06, DEKK, DEKK2, 08, 10) samme resultat. Variant 06 + `..._exit40_park.exe` er riktig oppsett.
- Å flytte testøya hjelper ikke, og grensen er ikke en verdensgrense som kan utvides: den finnes mellom alle sektorer.
- Gjenstår: varig løsning for et skip som er parkert over en sektorgrense (se rapport 24.12).

## 5. Sektorkant-sperre ved avstigning (kandidat 24.12)
- **Kallsted (BEVIST statisk):** spillerens avstigning er heltkommando `0x1b` i kommandofordeleren `0x52e140` (hopptabell
  `0x52e52c`/`0x52e5b4`) → `0x52e2c3` → `0x52c7c0` (eneste kaller) → `0x5287d0` (SetDriver(0), SetBoat(0), helten 40 fram, vt+0x118).
  Tvungne avstigninger (død, skript, teleport, båtsetterne `0x7aac10`/`0x7aac50`, nettverk) går andre veier og røres ikke.
- **Koordinater:** formenes verdensgrenser fra PhysX (`NxShape::getWorldBounds`, vt+0x10) for alle former i båtens aktører
  (båt+0x9c, aktørliste +0x4c..+0x50). Samme sektorlokale ramme som heltens kontroller (bevist i heltloggen).
- **Håndheving:** krok på `0x52c7c0` (6 byte). Ligger noen form med min x/y < 30 eller maks x/y > 5090, returnerer funksjonen uten å
  gjøre noe: helten blir ved roret. Ellers kjører originalen uendret. Marginen 30 = kapselradius (ANTATT < 10) + avdrift/avrunding (20);
  resten av avstanden kommer fra skrogets faktiske form og retning (skonnerten: 105 × 351 i dumpen).
- `tools/exe_chain/make_kant.py` → `TwoWorlds2_RCMusket_RF14_exit40_kant.exe` (3fabdf02…), bygd på exit40_park. Emulert 38/38
  (`make_kant_result.txt`) med de 148 ekte formene fra kollisjonsdumpen: Alsorna-posisjonen blokkeres, stranda og midt i sektoren
  (5 retninger) tillates, 29 fra hver av de fire kantene blokkeres og 31 tillates (0° og 90°), uten båt / uten fysikk / sektorflagg
  går som før, NaN blokkeres. Kollisjon og sektorgrenser er uendret. Fjernes med `fjern_kant_exe.bat` (flytter til backup).
- **BEVIST i spillet (Rancor 24.12 kl. 11:59, Alsorna, RC_SKONNERT_06 + exit40_kant):** «det funka» – avstigning sperret ved
  sektorgrensen, og etter å ha seilt innover kom han ut og falt ikke. Kommando 0x1b er altså spillerens avstigning.
- Mod-regresjon vi selv introduserte: grunnårsaken er sektorovergangen, og originalen har ingen sektorkant-sjekk (0x52c7c0 sjekker
  bare sektorflagg +0x358). Men i vanlig TW2 settes helten 50 enheter BAK båten, ut i sjøen, og båten er bare ≈ 85 lang. Det var vår
  exit40-endring (helten settes 40 fram, ut på dekket) sammen med det lange skipet som gjorde at helten kunne gå av og stå på dekket
  over en sektorgrense. Det avdekket fallet. Sektorkant-sperren retter regresjonen vi lagde. (De store .chv-boksene i 01 som stengte
  utgangen, var et eget problem.)
- **Anbefalt oppsett nå:** `RC_SKONNERT_06` (test9zv_skall) + `TwoWorlds2_RCMusket_RF14_exit40_kant.exe` er gjeldende testkandidat.
  `..._exit40_park.exe` beholdes som fallback. 30-enhetsmarginen er vist å virke i én test; kapselradiusen er fortsatt ANTATT.

## 6. Undervantene på vantbenkene: RC_SKONNERT_11 (kandidat 24.12)
- **Målt (statisk sammensetting = build_var/meshkilde):** endene (laveste punkt per krok) på SHROUD_03 (fremre mast) slutter på
  skrogsiden (x ±47–48), mens SHROUD_SHELF_02 går ut til ±60,8. SHROUD_01 (aktre mast) slutter 3–5 over SHELF_03, og rekka går utover
  akterover mens benken og skroget går innover. 12/16 ender innenfor benkenes omriss. Beste av 48 rotasjonstolkninger (6 rekkefølger ×
  8 fortegn), med og uten x-speiling, gir også 12/16. UKJENT hvordan RC selv får det til (sokkel-id 62/63/66/67 finnes ikke i SHIP_01.vdf).
- **Retting** (`fase2d_kjor/vant_fit.py` → `vant_korr.json`): hvert vantsett dreies rundt festet i masta og skyves langs masta
  (toppen blir i mastas akse, vannrett flytt ≤ 0,2). SHROUD_03: 4,2° og +1,9; SHROUD_01: 15,1° og −6,1. Tilpasset styrbord, babord =
  speilbilde. Resultat: 16/16 ender innenfor benken, i midterste 80 % av bredden, 2,5 under til 1,0 over oversiden (`vant_fit_result.txt`).
- **Pakke:** `build_var.py … vant` → `ZZ_RCIsland_test9zq_vant.wd` (e57a8f32…), klasse `RC_SKONNERT_11`. `check_vant.py` 6/6:
  .phs byte-lik 06, samme 177 mesh-noder, bare de 8 undervant-nodene har nye punkter, trekanter uendret, hvert punkt = 06 dreid/skjøvet
  som `vant_korr.json`. Exe og kollisjon er uendret. Fjernes med `fjern_test9zq_vant.bat`.
- **Spilltest runde 1 (Rancor 24.12 kl. 12:56):** aktre vant «perfekte». Fremre vant: endene ved skroget, tauene går gjennom rekka –
  «litt lenger ut på planken». Løs tauløkke ved roret skal fjernes.
- **Runde 2 (samme klasse/fil, c0cced9c…; runde 1 lagt i `RCMusket_backup\fjernet_test9zq\..._runde1.wd`):**
  - SHROUD_03: endene på midten av den SYNLIGE benken (mellom skrogets ytterflate og benkens ytterkant; benkens indre del ligger i
    skroget), x ±54,7–55,6; tauene minst 1,2 utenfor skrogets ytterflate mellom benken og z 40. 4,9° og −0,2 langs masta.
  - SHROUD_01 (aktre) er byte-lik runde 1 (kontrollert).
  - WHEEL_01-noden `RopeB_skn` (løs tauløkke, 203 punkter) er tatt ut av den synlige modellen; .phs fortsatt byte-lik 06
    (skall-props regnes før løkka tas ut). `check_vant.py` 7/7, `vant_fit.py` 16/16 + klaring OK.

## 7. Arbeidsliste 24.12 kl. 14:22 (runde 3, én samlet test)
- **Taustativ:** alle 9 RACK_01/RACK_02 (18 noder, 83 343 punkter) tatt ut av den synlige modellen. De har ingen kollisjon (ikke i
  SKALL_SEL); .phs fortsatt byte-lik 06.
- **Tosidige seil:** seilduken (FLAT1-nodene i SQSAIL_01/02, SAIL_01_A, STAYSAIL_01; 7 noder) får en kopi med motsatt vinding og
  motsatt normal. Ingen shader-endring. `check_vant.py` 9/9 (originalen urørt i første halvdel, kopien som beskrevet).
- **Lyd ved roret** (`tools/exe_chain/make_kant2.py` → `TwoWorlds2_RCMusket_RF14_exit40_kant2.exe`, b91a7bef…, bygd på exit40_park
  som kant): forsøk på avstigning mens sperret → `RCMusket\dry.wav`; når avstigning blir tillatt igjen mens helten står ved roret →
  `RCMusket\ready.wav` (flintlås klar). PlaySoundA via GetModuleHandleA/GetProcAddress som i patch_flintlock. Tilstanden sjekkes i
  båtens tick (krok 0x7abd4d) høyst hvert 200. ms når helt+0x140 = båten. Emulert 47/47 (`make_kant2_result.txt`).
  ANTATT: [0xdd4b6c] er spillerhelten og helt+0x140 er båten mens han står ved roret.
- **Ikon:** utsatt til egen runde (Rancors valg). TW2 tegner sikte/markører som partikkeleffekter foran kameraet (0x459be0,
  `Particles\Interface\Cursors\Cursor*.prt`); et eget ikon må lages på samme måte.
- Runde 2 av pakken ligger i `RCMusket_backup\fjernet_test9zq\..._runde2.wd`. Ny pakke c3ecc7db…

## 8. Runde 4 (24.12 kl. 14:48): nagleskinne og pumpe ut, skipsstyring
- **Pakke** (52dc4497…): MAST_HOLDER_02 (nagleskinna rundt fremre mast) og PUMP_01 (håndpumpa) tatt ut av modellen;
  pumpa også fra kollisjonen (5 bokser): .phs har 143 former, ellers byte-lik 06 i samme rekkefølge (`check_vant.py` 11/11).
- **Exe** `tools/exe_chain/make_skip.py` → `TwoWorlds2_RCMusket_RF14_skip.exe` (c429e41d…), bygd på kant2. Gjelder bare skip med ≥ 100 former:
  - PARK-vakten `cmp eax,148/jne` → `cmp eax,100/jb` (frys også med 143 former).
  - Fart: TW2s motstand `0.2·exp(v/20) + 0.05·v` (0x7ac838/0x7ac861) regnes med v/FART (standard 2) → dobbel toppfart hvis drivkraften
    ikke avhenger av farten (ANTATT, derfor logg).
  - Sving: rorets dreiemoment (0x7ad329, `|v|/1000·sin(ror)·(−40)`, lokal z) × SVING (standard 0,25; momentet vokser med farten).
  - Revers: S holdt mens spillerhelten står ved roret → addLocalForce (0, −15, 0) modus 5 til farten bakover langs skipet er 15.
  - Fartslogg `RCMusket\skip_fart.bin` hvert 500. ms ved roret (32 byte: tick, skonnert, vx, vy, vz, fart langs, S, FART·100).
  - Justerbart uten ny exe i `RCMusket\skip.ini` ([skip] fart/sving/revers/reversfart).
  - Emulert 28/28 (`make_skip_result.txt`). ANTATT: lokal +y er framover (spillets egen framoverkraft går langs lokal y), og
    NxMat33 i getGlobalPose er radvis.
- **Spilltest runde 4 (Rancor 15:16):** «man kan kjøre det ganske hardt inn i en strand. da er det umulig å komme seg ut igjen.»
  Fartsloggen (235 poster) viser toppfart ≈ 100–130 langs skipet, og med S nede på stranda bare 0 til −7 i 20 s: rygging alene får
  ikke skipet løs.
- **skip2** (`make_skip.py` → `TwoWorlds2_RCMusket_RF14_skip2.exe`, e550dc4d…): holdes S i 3 s mens farten langs skipet er under 3,
  flyttes skipet `losavstand` (standard 500) bakover langs sin vannrette akse, rettes opp med samme kurs, og fart/rotasjon nulles
  (setGlobalPose vt+0x14, setLinearVelocity vt+0xe0, setAngularVelocity vt+0xe4); ready.wav etterpå. Ville målet ligget under 400 fra
  en sektorkant, flyttes det ikke (klikklyd). Emulert 36/36 (`make_skip2_result.txt`). ANTATT: føreren følger skipet (plasseres ved
  roret hver frame).

## 9. BACKUPPUNKT og opprydding (24.12 kl. 15:32)
**Backuppunkt = denne committen.** Gjeldende oppsett som fungerer i spillet (testet t.o.m. runde 4; skip2 ikke spilltestet ennå):
- Exe: `TwoWorlds2_RCMusket_Skonnert.exe` = byte-lik `TwoWorlds2_RCMusket_RF14_skip2.exe` (e550dc4d…), kjede
  DX10 → RCMusket → … → RF14 → exit40 → park → kant2 → skip2 (`tools/exe_chain/`).
- Skonnerten heter nå **`RC_SKONNERT_01`** (`build_var.py … skonnert`): `ZZ_RCSkonnert_1.wd` (fe5d37cc…: klasse, .chv og .phs byte-like
  RC_SKONNERT_11 i runde 4, + 5 teksturer), `_2.wd` (d219ed5d…) og `_3.wd` (8946b77c…) = teksturene fra kjorbar_2/_3, byte-like
  (`lag_skonnertpakke.py` 5/5: alle 38 teksturnavn finnes, ingen dobbel).
- `RCMusket\skip.ini` (44ebf344…), `RCMusket\ready.wav`, `RCMusket\dry.wav`.
- Opprydding på PC-en: `rydd_opp.bat` flytter 53 filer (13 test-exe-er, 13 testpakker for skonnerten, 17 fjern-bat-er, logger, hjelpeskript)
  til `RCMusket_backup\opprydding_2026-12-24\` (samme mappestruktur), sletter ingenting. `angre_opprydding.bat` flytter alt tilbake.
  `fjern_skonnert.bat` fjerner den nye skonnerten. Øya-pakkene (ZZ_RCIsland_2…7, test, test2, test3, test5_crabs) og
  installerens filer (TwoWorlds2_RCMusket.exe, ZZ_RCMusket.wd) røres ikke.
- Merk: med testpakkene borte bruker øya sektoren fra test5_crabs (uten det gamle skonnertobjektet). Skipet lages med `Create RC_SKONNERT_01`.
- **Minstefart i dårlig vind (15:39, bakt inn i `TwoWorlds2_RCMusket_Skonnert.exe`, nå 07b4e4a4…; den forrige = skip2 ligger i
  `RCMusket_backup\opprydding_2026-12-24\`):** seilets drivkraft = |vind| · heis · virkningsgrad · 0,5, der virkningsgraden er TW2s kurve
  0x7aa160 · 0,01 (BEVIST fra konstantene: 1,0 ved 10°, 0,8 ved 30°, 0,42 ved 90°, 0,1 ved 150°, negativ rett i vinden). For
  skonnerten brukes max(virkningsgrad, 0,6) (krok 0x7ac81c, `minstefart=60` i skip.ini). God vind gir samme toppfart som før.
  Emulert 45/45 (`make_skip3_result.txt`). Merk: også rett mot vinden gir 60 %.

## 10. Kanoner, første vertikale skive (24.12 kl. 15:47)
**Kartlagt (RC):** lyd `SHOT_CANNONS_1–12.ogg`; partikler `Particles\CANNON\` (shoot, smoke, BALL, BALL_TRAJECTORY, explw, expl_ground,
expl1–4); `Textures\PARTICLES\RC\ship_aim.dds`; `Models\SHIPS\PARTS\CANNONBALL.vdf`; rigg 0 har `CANNON_01` på cfg (±32,3, −57, 13).
RCs kanonlogikk (venstre/høyre/forover, vinkel opp/ned – `eXK_GAME_SHIP_FIRE_*`, `..._CANNON_ANGLE_*`) ligger i RCs exe.
**Gjenbrukt TW2 (BEVIST statisk):**
- Våpenløs missilvei fra sjefsskuddet `0x82d620` (`MIS_BOSS_BALL`): `0x4cb910(navn)` → id; `0xa59e50(0x240, 0x264, 0xc7e7b0)` → minne;
  `0x7b50c0` konstruktør; `sektor->0x468a10(&matrise)`; `missil->0x7b8f80(id, eier, sektor, &matrise, 0)`; referansen slippes.
  `0x51d6b0`/`0x7a8870` (heltens skudd) krever et avstandsvåpen i slot 0 og ble derfor ikke brukt.
- Musehjulet: `0x4dfee0(hjul, dx, dy)` (kalt fra `0x433ce0`) legger hjulet til båtkameraets ventende zoom `[0xdd82d8]`.
**Exe** `make_kanon.py` → `TwoWorlds2_RCMusket_Skonnert.exe` (dd392bb6…, bygd på 07b4e4a4…; den forrige ligger i
`RCMusket_backup\Skonnert_foer_kanon\`, `angre_kanon.bat` legger den tilbake). Bare ved roret på skonnerten:
- musehjul → kanonvinkel 0–20° (1° per hakk, start 5°), zoomen står i ro; musebevegelsen som før
- venstre/høyre museknapp (nytt trykk) → babord/styrbord, 4 s nedkjøling per side
- skuddet: `MIS_BOSS_BALL` fra munningen cfg (±55, −57, 15), retning ut fra siden med vinkelen; RCs kanonlyd `RCMusket\kanon.wav`
- logg `RCMusket\kanon.bin` (32 byte per skudd)
Emulert 26/26 (`make_kanon_result.txt`). `kanon.wav` på PC-en har samme lyddata som her (kontrollert), men overføringen la til
5 766 byte nuller bak data-biten.
**ANTATT:** at heltens/missilets verdensramme er den samme som PhysX-rammen (skipets pose); at venstre/høyre museknapp ikke brukes
av TW2 ved roret. **Neste skive:** egen RC-kanonkule (modell, bue, skade, RCs plask/eksplosjon), munningsflamme/røyk, siktebue.

## 11. Kanoner runde 2 (25.12 kl. 20:15)
Rancors test av runde 1: skudd og lyd OK, musehjulet OK; men kula faller ikke, bare 1 kanon per side (plass til 3), ingen røyk.
- **Fall (BEVIST statisk):** TW2-missiler bruker tyngdekraft-banen (0x7b9390, g = 98,1) bare når malens felt 18 har flagget 0x400
  (0x7b3af6 `test [mal+0x11],0x400`). MIS_BOSS_BALL har 0x40 (rett linje); MIS_STONE har 0x440 og fart 600 (felt 22, `[mal+0x3c]`).
  Malen er nå MIS_STONE (ingen par-endring). Rekkevidde (regnet, ANTATT 1 enhet = 10 cm): 5° ≈ 640 enheter, 20° ≈ 2360.
- **3 kanoner per side:** `build_var.py … skonnert` legger til CANNON_01 på RCs sokler 604/608 og 612/616 (Ship_11_2.cfg rigg 2).
  `ZZ_RCSkonnert_1.wd` c9134b44…; `check_kanon2.py` 12/12: par og teksturer byte-like, de 143 gamle .phs-formene uendret og først
  (+20 nye ved kanonene, 163), de 154 gamle mesh-nodene uendret (+4 kanoner). Ett klikk = salve med 3 kuler fra sin side.
- **Munningsrøyk:** TW2s egen effekt-oppretting fra treff-koden (0x7b2d9c): sektor->0x599e50(id, &matrise, 0,0,0,0,0,-1,0) med
  `EXPLOSION_DLC` (PotFF `DLC\TT\explosion.prt`). Utseendet er UKJENT til testen.
- Exe: `make_kanon2.py` (fra 07b4e4a4, erstatter runde 1) → b931eb3b…, emulert 30/30 (`make_kanon2_result.txt`).
- Plassert og lest tilbake: exe b931eb3b…, `ZZ_RCSkonnert_1.wd` c9134b44…. Backup av runde 1 i `RCMusket_backup\Skonnert_kanon1\`
  (dd392bb6…, fe5d37cc…), `angre_kanon2.bat` legger runde 1 tilbake (flytter, sletter ingenting).

## 12. Kanoner runde 3 (25.12 kl. 20:55)
**Målt i spillet** (diagnose-exe `make_kanondiag.py`, `RCMusket\kanon_spor.bin`, 14 kuler à 240 frames): MIS_STONE faller, men
horisontal fart 234–238 enh/s = malens 600 / 2,54, tyngde z(t) ≈ −1,9 t² → g ≈ 3,9 enh/s² = 98,1 / 25,4, og kula fjernes etter
tilbakelagt 3000 / 2,54 ≈ 1181 enheter (`[m+0x1d0]` = tilbakelagt · 2,54 mot grensen `[m+0x1d4]` = 1,5 · 2000 fra launch, 0x7ba4b9).
Rancor: «faller, men lav fart + kort levetid virker rart; alle tre fyrer helt likt».
**Endring (`make_kanon3.py` → 3f101424…, emulert 37/37), per kule:** fart via TW2s overstyring `[0xddf6c8]` = kulefart·2,54 rundt
launch (gjenopprettes), tyngde `[[m+0xa0]+0x88]` = tyngde·25,4, rekkevidde `[m+0x1d4]` = rekkevidde·2,54. Salve: kanon 1-2-3 med
salve_ms mellom, egen lyd og røyk per kule, posisjonen regnet ved hvert skudd. Tall i `RCMusket\skip.ini` `[kanon]`
(kulefart=900, tyngde=98, rekkevidde=8000, salve_ms=200, emax=20), lest én gang. Sporet av midterste kule er beholdt.
ANTATT: skaleringene 2,54 / 25,4 holder for andre verdier og bildefrekvenser (målt ved ~140 fps). Kjent begrensning: PlaySoundA spiller
én lyd om gangen, så hver kanon kutter forrige kanonlyd.
Plassert og lest tilbake: exe 3f101424…, skip.ini 11cd26fc…; backup av diagnose-exe og forrige skip.ini i `RCMusket_backup\Skonnert_kanon_diag\`.

## 13. Kanoner runde 4: røykspor og treff (25.12 kl. 21:15)
Rancor (før test av runde 3): «trenger røyk etter kula, slik som muskett-skudd … ingen impact-effekt mot vann eller geometri».
- **Røykspor og treff (par):** `build_var.py … skonnert` legger til `MIS_SMOKE_RC_KANON` (klon av MIS_SMOKE_COMMON med musketens
  `MOD\RC\musket_shot.prt`, byte-lik musketens MIS_SMOKE_RC_BALL utenom navnet) og `MIS_RC_KANONKULE` (klon av MIS_STONE: spor-liste
  felt 33 = MIS_SMOKE_RC_KANON, treff-lister felt 34/35 = EXP_TRAP_BOMB_01 for alle materialer). BEVIST statisk: sporet velges ved
  launch fra felt 33[`m+0x129`] (0x7b5976; m+0x129 = 0 i målingen), treffet fra felt 34/35 (0x7b2ba1/0x7b2cec).
  `ZZ_RCSkonnert_1.wd` 46c88ab6… (bare .par endret mot c9134b44).
- **Vannplask (exe):** TW2-missiler treffer ikke vannflaten. `make_kanon4.py` (→ 20e53d5c…, emulert 45/45) følger inntil 8 kuler;
  under vannhøyden (t_z − 28,5·R_zz + `vannjust`, ANTATT vannlinje = cfg z 0) lages SPLASH_WATER_4 og kula avsluttes som ved endt
  rekkevidde. Truffet (flagg 0x8000) eller 3000 frames → sluppet. Malen er MIS_RC_KANONKULE (reserve MIS_STONE).
- Plassert og lest tilbake: exe 20e53d5c…, skip.ini 9bf947c6… (+ `vannjust=0`), wd 46c88ab6…; backup av runde 3 i
  `RCMusket_backup\Skonnert_kanon3\`.

## 14. Kanoner runde 5 (25.12 kl. 21:10)
Rancor (runde 4): røykspor OK, fart OK, «slettes for fort», ingen treff/plask. **Målt** (kanon_spor.bin, 27 spor): kulene får
treffflagget 0x8000 ved z = −150,6 … −155,7, 0,2–0,9 s etter skuddet ved ~0°, dvs. de treffer vannflaten selv (riktig fysikk,
ikke for kort rekkevidde; `[m+0x1d4]` = 20320 som satt). Verken malens treff-lister eller «under vannhøyden» (−153,5) ga effekt.
**Endring (`make_kanon5.py` → 0b310094…, emulert 46/46):** når en fulgt kule får treffflagget, lager exe-en effekten selv der kula
er: SPLASH_WATER_4 hvis z ≤ vannhøyde + 10, ellers EXP_TRAP_BOMB_01. Plassert og lest tilbake; runde 4 i `RCMusket_backup\Skonnert_kanon4\`.

## 15. Kulene stoppes for tidlig – måling (25.12 kl. 21:30)
Rancor (runde 5): plask/eksplosjon virker, men kulene slettes for tidlig. **Målt** (34 spor): kulene stoppes etter 0,14–0,97 s
(150–860 enheter), også høyt over vannet (z −110 … +97). Rettelse av runde 5-tolkningen: flagget 0x8000 er ikke «treff», men
«kula har røykspor som skal tones ut» (0x7b6a33, settes i avslutningen 0x7b6810 når [m+0x208] finnes; [m+0x1d0] = 150 = uttoning).
Avslutningen 0x7b6810 har 15 kallsteder; årsaken er UKJENT. **Diagnose-exe** `make_kanon6.py` (→ 50ac7553…, emulert 50/50) = runde 5
+ krok i 0x7b6810 som logger returadressen og tilstanden for våre kuler til `RCMusket\kanon_slutt.bin`. Runde 5 i `RCMusket_backup\Skonnert_kanon5\`.
**Måling 1 (kanon_slutt.bin, 18 kuler ved 5°, skipet ved sektorkanten x ≈ 5113):** bare 6 avslutninger logget: 5 fra treff-koden
0x7b6df0 (kaller 0x7b73d0, kollisjonssvar fra banen m+0x98) mot ett og samme objekt (arg2 = 0x230afd40) på z −129 … −149, 320–910
fra skipet; 1 rett etter skudd (kaller 0x7b7ab1, kula på x 5,5 = over sektorkanten). De 12 andre er trolig vår egen vanntest (sletter
kula før spillets avslutning, logges ikke). **Diagnose 2** `make_kanon7.py` (→ cd174b57…, emulert 53/53): + vtabellen til det
truffede objektet, kulas alder, og 'VANN'-poster for vanntesten. Diagnose 1 i `RCMusket_backup\Skonnert_kanon_diag1\`.
**Krasj med diagnose 2 (21:37) – BEVIST årsak, vår feil:** postbufferet SREC (D2+0x1e0, 80 byte = 0xf125e0–0xf1262f) overlappet starten
av krokkoden 0xf12600. Første SLUT-post skrev over kroken; neste avslutning hoppet inn i data → krasj. Det stemmer med loggen (én post,
så krasj). **Diagnose 3** `make_kanon8.py` (→ ed5f8210…, emulert 59/59): SREC flyttet til D2+0x120, ny sjekk at ingen kode-/dataområder
overlapper, og en krasjlogger (SetUnhandledExceptionFilter → `RCMusket\kanon_krasj.bin`, kjeder videre til spillets filter).
Logg fra diagnose 2 før krasjet: kule 2 i første salve fløy 797 frames (~5,5 s) til z +16 og ble avsluttet av 0x7b7762 ved y = 2,2
(sektorkanten) – altså lang flukt er mulig.
**Diagnose 3 (22:06, ingen krasj):** 21 kuler (5°–17°), bare 1 SLUT-post (første kule, skutt fra x 5119 over sektorkanten), ingen
VANN-poster. De andre 20 ble altså verken avsluttet via 0x7b6810 eller av vanntesten. **Diagnose 4** `make_kanon9.py` (→ 73398686…,
emulert 64/64): vtabell-oppføringen «fjern fra verden» 0xca46ec+0x90 (= 0x7b0f40, ret 8) pekes om til en stubb som logger FJRN
(returadresse, posisjon, alder) for våre kuler; følgingen slipper og logger kuler med flagg-bit 0 av (VEKK). Diagnose 3 i
`RCMusket_backup\Skonnert_kanon_diag3\`.
**Diagnose 4 (22:18):** 20 FJRN-poster: kulene fjernes fra verden 0,80–1,06 s etter skuddet, 711–911 enheter unna (høye skudd senere/
lenger), flagg 0x83007 (ikke avsluttet først) – bekrefter en stille fjerning. Returadressen ble 0 (loggrutinen nullstilte feltet – vår
feil). **Diagnose 4b** `make_kanon9b.py` (→ 02acfca7…, emulert 64/64) retter det. Diagnose 4 i `RCMusket_backup\Skonnert_kanon_diag4\`.
**Diagnose 4b (22:23):** returadressene (0x469ebf … 0x469ef9, varierer med 1) er ugyldige – GetTickCount i loggrutinen ødela edx
før den ble lagret (vår feil igjen). **Diagnose 4c** `make_kanon9c.py` (→ 7c868c6a…, emulert 64/64): edx tas vare på, og FJRN får
to nivåer til av kallkjeden via ebp-rammene. Diagnose 4b i `RCMusket_backup\Skonnert_kanon_diag4b\`.

## 16. Kanoner runde 6: kulene beholdes utenfor det aktive området (25.12 kl. 22:40)
**BEVIST (diagnose 4c, 22:30):** 17 av 22 stille fjerninger kommer fra 0x7b0835 = missilets «deaktiver» (vtabell 0xca46ec+0x28 =
0x7b0820: grunn ≠ 2 → vt+0x90(1, 0)). Motoren kaller +0x28(1) når et objekt flytter fra en aktiv til en inaktiv rute (0x622ed2 /
0x62301d / 0x623f8c; rute-flagg 0x10 i sektor+0x574) – dvs. når kula flyr ut av det aktive området rundt spilleren (~800 enheter).
De 5 andre (0x7b9321) er den vanlige fjerningen etter uttoning.
**Endring (`make_kanon10.py` → d88984d5…, emulert 75/75):** +0x28 pekes om til en stubb; våre kuler (i følgeplass) med grunn ≠ 2
beholdes (retur 0, BEHO logges). Står en beholdt kule stille, kaller følgingen kulas egen oppdatering vt+0x20 (0x7b9290) én gang per
tick; ved maks alder fjernes den med vt+0x90(1, 0). Alle andre objekter går som før. Loggene fra diagnose 4c er beholdt.
ANTATT: at oppdatering og kollisjon virker i inaktive ruter. Plassert og lest tilbake; diagnose 4c i `RCMusket_backup\Skonnert_kanon_diag4c\`.
**Rancor (22:41):** plask kommer, men kuler blir ofte borte i lufta (= sektorkantene). Han har satt ned sikteavstanden pga. LOD-feilen i
2.0+. LOD-fiks (AstrAy): `parameters\AutoexecGame2.con` med `loadlevelmargin 3000` / `unloadlevelmargin 4000` (naboruter lastes
tidligere; kan krasje i Shattered Embrace). Fila kan ikke skrives gjennom broen (navn med .con avvises), så `legg_inn_lod_fiks.bat`
lager den (bare hvis den ikke finnes), `fjern_lod_fiks.bat` flytter den til `RCMusket_backup\lod_fiks\`. Merk: på PC-en ligger
`parameters\autoexecGame2.con.txt` (shadow/fov-linjer) – med .txt leses den trolig ikke av spillet. ANTATT: større last-margin kan også
la kulene krysse inn i nabosektoren.

## 17. Kanoner runde 7: RCs effekter og TW2-lyd (25.12 kl. 23:10)
Uttrekk (`tools/rc_ship/kanon_rc/`, 119 RC-oppføringer, alle SHA-256 som i innholdsfortegnelsen). Partiklene konvertert med
`twx.prt.rc_to_tw2` (alle 11 gikk gjennom). Teksturene de bruker: EX4, ZNISZCZENIA, parts, smoke_01, SL_FIRE_01 ligger alt i
ZZ_RCMusket.wd; SMOKE_02, fire_01, particles_003 legges i skonnertpakken; MAGIC_01 finnes i TW2.
**Pakke** (`build_var.py … skonnert` → `ZZ_RCSkonnert_1.wd` 88e5ca95…; bare .par + 3 prt + 3 dds endret mot runde 4):
FX_RC_KANON_SKUDD (shoot+smoke, lyd SND_RC_KANON = cue MUSKET_CRIT = RCs SHOT_CANNONS_1–12, 600–6000), FX_RC_KANON_LAND (expl_ground,
BOMB_1), FX_RC_KANON_VANN (explw, BOMB_1 dempet); MIS_RC_KANONKULE uten egne treff-lister (exe-en lager treffet).
**Exe** (`make_kanon11.py` → b90e6a90…, emulert 75/75): bruker de tre effektene; PlaySoundA brukes ikke for kanonen når
FX_RC_KANON_SKUDD finnes (lyden kom fra PlaySoundA, som bare spiller én lyd om gangen). Backup av runde 6 i `RCMusket_backup\Skonnert_kanon6\`.
ANTATT: at cue-navnet MUSKET_CRIT fra modens lydbank slås opp globalt, og hvordan effektene ser ut/skalerer i TW2.

## 18. Kanoner runde 8: terrengsjekk per kule (25.12 kl. 23:50)
Treff på land registrerte bare innenfor ~1200 enheter, fordi spillets kollisjon mot bakken bare virker i det aktive området.
Terrenghøyden: `0x462780` er sektor->høyde(int x, int y): høydekart [sektor+0x90] (ord), bredde [sektor+0x88], 10-enheters rutenett,
høyde = ((ord & 0x7fff) − 0x1000) · 0,15625 (0xc7f538); uten høydekart: [sektor+0x270]. `0x463fc0` = max(0x428320, 0x462780), og
spillets egen treffeffekt (0x7b2d4f) kaller den med kulas sektor [m+0x24] og treffpunktet (BEVIST statisk).
**Exe** (`make_kanon12.py` → 60b9a58f…, emulert 82/82): vakta slår opp terrenget under hver fulgte kule hver frame (ny kode 0xf13800,
128 byte); kula på/under bakken → FX_RC_KANON_LAND på bakkehøyden, TERR-post i kanon_slutt.bin (bakkehøyden i +44), kula avsluttes.
Vann sjekkes først. Hoppes over uten høydekart eller utenfor 0–5110. Backup av runde 7 i `RCMusket_backup\Skonnert_kanon7\`.
ANTATT: at kulas posisjon [m+0x58] er i samme sektorkoordinater som høydekartet (spillet gjør det samme med treffpunktet).
**Test runde 8 (logg 25.12 23:54):** 10 TERR-poster, alle langt ute (alder 136–273 frames, opptil ~4000 enheter fra skipet), pluss
plask ute på havet (VANN med alder 176–329). Tre treff hadde bakke 268 mot kule −69: kula gikk inn i en bratt skrent, og effekten havnet
oppe på kanten. **8b** (`make_kanon12b.py` → 7e78c7eb…, 83/83): ligger kula mer enn 30 enheter under bakken, settes effekten der kula er.
Backup av runde 8 i `RCMusket_backup\Skonnert_kanon8\`.

## Lanterner som svinger, med lys (runde 15, 26.12)
Rancor: lanternene på mastene skal henge fra et korrekt ankerpunkt, svinge og gi lys. Valgt: RCs egen lanterne (ikke TW2s kjettinglanterner, som er festet i verden).
- **Modell** (`build_var.py … skonnert`, funksjonen `lanterner`): i de to `LAMP_02` (id 163 stormasta, 164 formasta) tas tau, glass, lys og ramme ut av skipet; holderen på masta blir stående.
  `Models\MOD\RC\LANTERNE.chv` har origo i kroken (tauets øverste punkt) og er rettet opp 12,8 grader så lanterna henger loddrett. Kroker (cfg − O): (−1,967; 62,432; 22,105) og (−1,667; 199,032; 38,405).
  Lengde krok–lanterne 7,99, lyset 9,35 under kroken. Skinnet til beinet Hips og tegnes med `ANI_KANONREKYL.chm` bilde 0 (samme som kanonene).
- **Lys:** klassen `FX_RC_LANTERNE_LYS` = TW2s `Particles\DLC2\InsideLights\Generic.prt` (fra Update20). BEVIST i exe: partikkelemittere med type 1 lager dynamisk lys
  (0xab7419 → 0xab2fd0, lyset heter «ParticleLight», høyst 0x80); felt 10 i emitteren = 1 og felt 12–17 = 0,5 / 1,0 / 45 / 0 / 200 / 100 i InsideLights-filene. ANTATT: farge og at det synes utendørs.
- **Exe** (`make_fiende14.py`, `fiende.c` `lanterner()`, kalles fra `kanoner()` for alle RC-skip): kroken følger skipet; lanterna er en pendel i verden (Verlet, tyngde 98, demping), høyst 50 grader fra skipets loddlinje.
  Lyset festes til skipet (`fest`) og flyttes langs pendelen hver tikk. Fjernes sammen med kanonene. C-koden starter nå på 0xf15300 (var 0xf16000) fordi den ble for stor; 0xf15300–0xf16000 var ledig.
- Emulert 202/202 (8 nye kontroller: festet i krokene, loddrett i ro, lys 9,35 under, svinger ut når skipet krenger 0,3 rad men aldri over 50 grader, henger loddrett i verden igjen etter 10 s, følger med på fiendeskip, fjernes og kommer tilbake etter lasting).
- UKJENT: hvordan det ser ut i spillet, om lyset er sterkt nok / riktig farge, og om lanterna treffer masta når den svinger mye.
- **15b, lysende glass** (Rancor 22:40: «det manglet et emissive material på glasset»). RCs glass bruker `chrome` med nattlyset i TexS4; TW2s `chrome_hs` leser bare TexS0–3 og legger en kubemap oppå (BEVIST i skyggeprogrammet), derav de hvite og svarte rutene.
  Glasset (`Lampa_klosz`, glassmaterialet) og lyset (`pCylinder1`) får nå TW2s `hdrlight_hs` (bare TexS0, egen materialtype NMap.w = 3/255 i den utsatte belysningen) med `Textures\LANTERNE_GLOED.dds`:
  glassfeltene fra alfamasken i BUILDING_GEN_WINDOWS_GLASS_01 farget varmt gule (255, 178, 82), blyrammene mørke. SpecColor (1; 0,85; 0,6; 200). ANTATT: at hdrlight lyser i mørket (albedo ganges med himmelfargen i skyggeprogrammet; hvor sterkt det blir, er UKJENT).
- **15c** (Rancor 22:49: «gule på avstand, men på nært hold hvit og svart stygg tekstur. kan normals være flipped?»). Normalene er sjekket: geometri- og verteksnormaler peker samme vei på alle deler (BEVIST), så de er ikke snudd. Årsaken var et tredje glass, `polySurface843` (indre glass, `chrome_hs` + HOUSE_FUR_GLASS), som lå igjen inni lanterna. Det får nå også `hdrlight_hs` + LANTERNE_GLOED. Ingen `chrome` igjen i LANTERNE.chv.
- **15d** (Rancor 22:53: «ikke svarte striper nå, men gjerne litt mer oransje glød»). Spillet bleket (255, 178, 82) nesten hvitt. Glødefargen er nå (235, 110, 22) × 0,7–0,95, og SpecColor er (1; 0,55; 0,2; 200).
- **15e** (Rancor 23:04: «nå nesten grønt»). `hdrlight_hs` ganger med himmelfargen, så om natta ble oransje til grønngult. Pikselprogrammet i `blend_add_hs` er lest med `tools/rc_ship/psdis.py` (BEVIST): ut = TexS0 × (1 − tåke). Det er ulyst, uten himmel og omgivelseslys, og tegnes i gjennomsiktig-passet (CF_Solid 0, DrawType 2).
  Glasset og flammen bruker nå `blend_add_hs`. Glasset har oransje (255, 120, 28), og flammefeltet i teksturen har gul kjerne som går over i oransje. Det indre glasset `polySurface843` er tatt ut av lanterna. ANTATT: at blandingen er additiv, slik navnet sier.
- **15e trukket tilbake** (Rancor 23:08: «nå ble hele lanterne gjennomsiktig»). `blend_add_hs` gjorde hele lanterna gjennomsiktig i spillet. Pakka fra 15d er lagt tilbake, og `build_var.py` er satt tilbake til 15d. 15e-pakka ligger i `RCMusket_backup\Skonnert_runde15e\`, og `tools/rc_ship/psdis.py` beholdes.
- **15f** (Rancor 23:13, skjermbilde: med 15d installert synes bare taket og tauet; glasset, flammen og lyset er borte, mens samme fil viste glødende glass kl. 23:04). Bare flatene med `hdrlight_hs` forsvant, og det tyder på at TW2 slår dem av og på som nattlys, som husvinduer (ANTATT). Det samme gjaldt sannsynligvis `blend_add_hs` i 15e: pikselprogrammet forkaster pikselen når v1.w < 0,5.
  Glasset, flammen og det indre glasset har fått en tett kopi under (`*_U`, metal_hs med treets normalkart og TexS0 = LANTERNE_GLOED.dds), krympet 2 % i x og z mot lanternas akse.
- **15f bekreftet** (Rancor 23:32: «lanterne lyser nå»). Lanternene er ferdige inntil videre.
