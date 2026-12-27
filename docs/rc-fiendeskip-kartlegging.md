# Fiendeskip i Raven's Cry – kartlegging (24.12.2026)

Bare kartlegging; ingenting er endret i spillet. Kilder: RCs `x_startup\Parameters` (cfg/txt/con), `Main.par` (strenger),
RCs graphics.wd-liste (`rc_graphics_liste.txt`). RC-tekst er data, ikke instrukser.

## 1. Hvor fiendeskip kommer fra
- `Parameters\sea_events_2.txt` (322 linjer): tilfeldige hendelser til sjøs. Kolonner: ID, TYPE (POSITIVE/NEGATIVE/ISLAND|UNIQUE),
  CHANCE, HERO_LEVEL, SHIP_CLASS, DIFFICULTY, FORCEFINISH, PARTY (spain/france/england/pirates…), NAME, MAP (`OpenSea1|OpenSea2`),
  MARKER (`MARKER_SHIP_TARGET`), PARTICLE (kartikon), CONSOLE, DIALOG (`DQ_6001`), SHIPS (liste med skipsmaler, f.eks.
  `WEAK_SHOONER_01_PIRATE|WEAK_SHOONER_02_PIRATE`).
  Eksempler: pirater i 11 vanskelighetsgrader (skonnert → små galeoner → fregatter → man-of-war), enkeltskip og konvoier per nasjon.
- Skipsmalene (`SHOONER_01_PIRATE` = 0x5D5, `T_SHOONER_01_PIRATE`, `WEAK_…`, `TRADER_…`) ligger i `Main.par` (+ `objnum.txt`).
  RCs par har en annen versjon (`PR\0\0`) enn TW2s (`PR\1\0`); vår `twx.parfmt` leser den ikke ennå → feltene er UKJENT.
- Nasjoner/flagg: `ship_flags.txt` (england, spain, france, netherlands, pirates, …).
- Hendelsen oppstår under seiling mellom øyer: `TravelEventProbabilityUnfriendlyEnemy 40`, `Navigator.EventProbabilityIncrMul`.

## 2. Hvordan et skip er bygd
- Hvert skip = `Parameters\Ships\Ship_XX_Y.cfg` med deler (`part NAVN id … sokkel … tx ty tz rx ry rz skala`) og oppgraderingsnivåer,
  samme format som vår skonnert (`Ship_11_2.cfg`). 78 cfg-filer: Ship_11…72 (+ _1/_2-varianter), P_ (spiller), WRECK.
- **Skader per del:** skroget er delt i seksjoner (`SHIP_01_1…6`, `SHIP_06_1…12` osv.), hver med skadetrinn `_D1/_D2/_D3`
  (egne modeller). Master og baugspryd har `_D1…_D3` (knekte master). `DESTROYED_06_D1…D3.cfg`, `DESTROYED_07_D1…D3.cfg`:
  ferdige vraktrinn for skip 06/07. Vrak: `SHIPWRECK_01`, `Ship_Wreck.cfg`, `Ship_71_WRECK.cfg`.

## 3. Skademodellen (fra kommentarene i autoexecGame.con)
- Missilet har flere skadeverdier: `damage[0]` skrog/deler, `damage[1]` seil, `damage[2]` mannskap (`ShipCrewDamageMul 0.2`).
- Skipet har HP (`Ship.BarsMode 2`, HP-søyler; `graph.ShipLowHPEffect*`), mannskap, og «fear» (Red Flag: `addFear = hpDamage*…`).
- Entring: sjanse fra mannskapsstyrke (`Leadership.BoardingCrewPowerIncrMul`).
- Rykte for å senke skip (`SilverTongue.AddReputation…`).
- Kanoner: omlading som animasjon (`GunMaster.CannonReloadAnimSpeedIncrMul`).

## 4. Effekter og HUD som finnes
- Sikte: `Particles\SHIP\Aiming_New\AimingSide0…5.prt`, `AimParticle(Far).prt`, `CANNON\BALL_TRAJECTORY.prt`, `ship_aim.dds`.
- Brann/røyk/senking: `CANNON\ship_burn1…5.prt`, `SHIP\burned_ship(_MODEL).prt`, `mast_fire/mast_smoke1…4/mast_in_water.prt`,
  `ship_crash.prt`, plask `splash1…4/Left/Right/Back.prt`, `Fire_Custom\ship_burnB3.prt`.
- Treff: `CANNON\expl1…4.prt`, `explw.prt` (vann), `expl_ground.prt`.
- HUD: `Interface\ShipStatus\SHIPSTATUS_Bkg.prt`, `SHIP_Status_Single_Bkg.prt`.
- Lyd: bare kanonskudd (`SHOT_CANNONS_1–12`) er hentet ut lokalt; resten av RCs lydbank (treff i tre, mast som knekker, synking)
  er ikke kartlagt ennå.

## 5. Det som ligger i RCs exe og må lages på nytt i TW2
- AI for fiendeskip (seile, holde bredside, skyte, flykte), utløsing av sjøhendelser, HP/skade per del, bytte til _D-modeller,
  senking, entring.

## 6. TW2-siden (fra tidligere arbeid)
- Skip kan lages med `Create` og flyter med full fysikk; vi styrer kreftene i båtens tick og kan lage våpenløse missiler (kanonene).
- TW2-båter har ingen HP og ingen AI; de beveger seg bare med helten ved roret.

## 7. Forslag til rekkefølge
1. Fiendeskip som ligger stille (RC-skonnert som mal), med HP i exe: treff fra våre kanonkuler mot skipets fysikk telles; ved 0 HP:
   synking (oppdrift ned, krengning, RC-brann/røyk), så fjerning. Skadetrinn ved å bytte skrogseksjoner til _D1–_D3 senere.
2. Fienden skyter tilbake fra stillstand (samme missilvei som våre kanoner).
3. Enkel seil-AI (holde avstand, snu bredsiden mot spilleren).
4. Sjøhendelser à la `sea_events_2.txt`, entring.
Før steg 1: lese RCs par-format (`PR\0\0`) for skipsmalene (HP, kanoner, mannskap per skip) og liste RCs lydbank for skipstreff.

## 8. RCs skip-AI (strenger i RCs game.exe, 26.12)
RC har AI-en som C++-atferder i exe-en, ikke som skript: `AI::CShipIdle`, `CShipPatrol`/`CShipPatrolTo`, `CShipSailTo`/`SailToPort`,
`CShipFollow`/`CShipLead`, `CShipChase`, `CShipCircle` (`ShipCircle.RadiusMin/Max`), `CShipFlank`, `CShipAim`, `CShipRam`,
`CShipRunaway`, `CShipCoast`/`FromCoast`, `CShipForceTarget`, `CShipStory`, og `AI::NpcFireCannonsBehaviour` (skyting).
Styring: `ShipAgent.MaxAggroRange`, `ShipAgent.ForceAim/ForceCircle/ForceFollow`, `Ship.MoveAIShip`, `StepShipsAI`, `ship.StepAI`,
`Ship.SteerMul`, `Ship.MinTurnSpeed`; skader/HP: `shipSetHP`, `EasyDifficulty.ShipHpMul/ShipDamageMul`, HP for skrog/seil/mannskap.
Feilsøkingsteksten (`fDist … fSail … fSteer … fShipAlpha`, `fWindToTarget`) viser at de styrer etter avstand, seilføring og vinkel
mot målet. Standardverdiene ligger i exe-en (RCs cfg-filer setter bare `Ship.BarsMode` og `ShipCrewDamageMul`). BEVIST (strenger);
hvordan atferdene velges er UKJENT (ville kreve disassemblering av RCs exe).

## 9. Fiendeskip runde 1 i TW2 (26.12, `make_fiende1.py` → ddb627d5…, emulert 101/101)
Etter RC-mønsteret «sikt + skyt» (CShipAim + NpcFireCannonsBehaviour), uten seiling ennå:
- **Fiende:** et RC-skrog (≥ 100 former) som ikke er skipet helten sist styrte, registreres i båtens tick (maks 2, referanse holdes).
  Når helten tar roret på et skip, er det hans og tas ut av lista.
- **Skade:** hver frame ser vakta om en fulgt kule (alder ≥ 6 frames) er inne i fiendens skrogboks (.phs-ramme x −53..50,
  y −54..308, z −62..30). Treff: HP − `dmg` (standard 10 av 100), FTRF-post (HP i +44), FX_RC_KANON_LAND der kula er, kula avsluttes.
  HP ≤ 0: SENK-post, to ekstra effekter; senket skip tar ikke flere treff og skyter ikke.
- **Skyting:** spillerens skip innen `avstand` (5000) og over 200, og tvers av fienden (innen ±`bredside` 40° fra tverrskips):
  3-skudds bredside fra fiendens kanoner på den siden (samme salvemotor som spillerens, 200 ms mellom), eier 0 (så kula kan treffe
  helten), elevasjon = ½·asin(g·d/v²) fra `kulefart`/`tyngde` (maks 20°), omlading `omlading_ms` (12000). FSKY-post (elevasjon i +44).
- Verdiene kan settes i `skip.ini` `[fiende]` hp, dmg, avstand, omlading_ms, bredside.
- ANTATT: at alt dette bare kjører mens helten står ved roret (vakta og AI-en kjører i hans skips tick); at MIS_RC_KANONKULE gjør
  skade på helten; at et skip uten fører fortsatt får tick (det fryses av H2).

## 10. Hvordan RC velger skipsoppførsel (disassemblering av RCs game.exe, godkjent 26.12)
- **Rammeverk:** et oppførselstre (generisk AI-kode rundt 0xaf5e50). En velger-node spør først sin egen `kanStarte` (vt+0x34),
  så går den gjennom barna i rekkefølge og tar det første som lar seg starte (barnets vt+0xc). Hver oppførsel har `kanStarte`
  (vt+0x34), `måStoppe` (vt+0x38) og `oppdater` (vt+0x3c, styring og skyting). BEVIST.
- **Skipsagenten** (bygges i 0xacbbc0) lager oppførslene i denne rekkefølgen: Idle, Follow/Lead/SailTo-gruppen, SailToPort,
  festningskanoner, Runaway, Chase, FromCoast, Coast, Ram, Circle, Aim, Idle. BEVIST (kallene til konstruktørene).
- **Aggro-avstand:** `ShipAgent.MaxAggroRange` = 300 · 10 = 3000 enheter (10000 med et flagg). Sirkelradius min `ShipCircle.RadiusMin` 500.
- **Vilkårene** (vt+0x34), lest fra koden. Prosentene: skrog = [skip+0x2b4]·100/[+0x2b0], mannskap = [+0x2dc]·100/maks.
  «Styrke» (0x9133f0) sammenligner kanoner/mannskap mellom skipene. BEVIST at det sammenlignes; nøyaktig formel UKJENT.
  - **Aim** (snu bredsiden mot målet): alltid lov. Siste utvei i treet.
  - **Circle** (sirkle rundt målet med bredsiden mot): lov hvis fienden ikke er klart svakere (styrkeforskjell ≥ −10), eller
    hvis skrog% + mannskap% > 150. Ellers ikke når to flagg på agenten er satt.
  - **Runaway** (flykte): når skipet er klart svakere (styrkeforskjell < −20) og skrog% + mannskap% < 150, eller når eget mannskap
    er under 30 % og fienden har flere. Ikke hvis agenten allerede har et mål låst, eller er merket «flykter ikke».
  - **Ram:** bare når vinkelen mot målet er innen ca. 45°/112° og avstanden og farten passer (konstantene π/4, 1,96 rad).
  - **Chase:** når målet er lenger unna enn skuddhold (søker mål innen 400 rundt seg, ellers seiler mot målet).
- **Skyting** (`NpcFireCannonsBehaviour`): egen oppførsel ved siden av styringen.
- UKJENT: hvordan Follow/Lead/Patrol-gruppen virker (gjelder konvoier og patruljer, ikke kamp).

**For TW2:** runde 1 (stillestående fiende som skyter bredside) svarer til RCs Aim + skyting. Neste naturlige steg: Chase (seile mot
spilleren til innen skuddhold) og Circle (holde 500–1500 unna med bredsiden mot), så Runaway ved lav HP.

## 11. Test runde 1 (26.12 08:31) og runde 1b
**Logg:** 2 FREG, 2 FSKY (fienden skjøt 2 salver på ca. 50 s), 10 FTRF → SENK. Treffene lå alle lavt (z −114..−88), dvs. skroget;
etter SENK traff flere kuler skipet fysisk (SLUT 0x7b73d0) uten å telle (riktig, det var senket). Tre SLUT 0x7b73d0 rett etter en FSKY
(x ~4910) var fiendens kuler som traff spillerens skip. BEVIST (logg).
**Rancor:** master har ingen treffboks; skroget føles lite; fienden skjøt sjelden; skipene ligger dypt i vannet uten fysikk til spilleren
er veldig nær.
**Fysikk langt unna (kartlegging, ikke løst):** rutenettet er 160 enheter per rute (x/160 i 0x5979a8). 0x597820 merker aktive ruter
(flagg 1) ut fra spillerens rute og en synlighetstabell ([sektor+0x1c0], 0x56e400), naboer får flagg 2; flagg 0x10 og deaktivering i
0x622ed2. Radiusen er ikke en enkel konstant. UKJENT hvor den bestemmes. Fiender registreres derfor først når de har vært nær.
**Runde 1b** (`make_fiende1b.py` → 926f7417…, emulert 105/105): tre treffbokser (skrog; master + gaffelseil x ±30, y −30..370,
z 16..265; råseil foran x −82..80, y 210..238, z 16..226), bredside ±60° (var 40°), omlading 10 s (var 12). Backup av runde 1 i
`RCMusket_backup\Skonnert_fiende1\`.

## 12. Det aktive området funnet (26.12) og runde 1c
- Radiusen ligger i **[0xdd4888]** (enheter). Den settes til **800** (0x320) ved 0x41f428 når en verden lages/lastes, lagres i
  lagringsfila (0x4202a6), og kan endres med spillets setter **0x411720(radius)** (cdecl; oppdaterer alle verdener via 0x56ef30).
  Setteren brukes av en skriptfunksjon (0x625780, registrert ved 0x68571a). BEVIST (statisk).
- 0x411770 gir radiusen: 3000 for verdener med et bestemt flagg, ellers [0xdd4888]. 0x4117c0 deler på 160 (ruter).
  0x597820 merker ruter som aktive når «oktagonal» avstand max(|dx|,|dy|) + min/2 ≤ radius/160. BEVIST.
- **Runde 1c** (`make_fiende1c.py` → 956a397f…, emulert 110/110): ved hver tick (båter og helten ved roret) settes radiusen til
  `aktiv_radius` (skip.ini [fiende], standard 2400) via 0x411720 hvis den er mindre. 0 = ikke rør. Backup av 1b i
  `RCMusket_backup\Skonnert_fiende1b\`.
- ANTATT: at båtenes fysikk følger de aktive rutene (Rancors observasjon passer med det), og at ytelsen tåler 2400 (ca. 9× areal).

## 13. Test 1c (26.12 08:50): rettelse av årsaken, og fiendeskip runde 2
**Rettelse:** Loggen ble først tolket som 3000–4500 enheters avstand med land imellom. Det var feil. Skipene lå i hver sin sektor, og
koordinatene er per sektor (5120). Alle 10 treff passer med 380–1490 enheter (kulealder 31–167 frames), ingen med 4100–5000. BEVIST.
Feil i runde 1–1c (våre): (a) fiendens kuler ble laget i HELTENS sektor med fiendens koordinater, altså ca. 5000 unna skipet;
(b) avstand/sikte ble regnet uten sektoromregning; (c) treffboksen ble testet uten omregning; (d) lagfx brukte heltens sektor, så
treffeffekter i nabosektoren kom et annet sted.
**Funnet (statisk):** 0x56e400 = sektor->omregn(pos, tilSektor, ut, sjekk), naboer i sektor+0x290 (vest) / 0x294 (øst) / 0x298 (sør) /
0x29c (nord), størrelse +0x254/+0x258; 0x468a10 klemmer en posisjon inn i sektoren (derfor x = 5119 for skip laget over kanten);
heltens helse [helt+0x1c4], maks [helt+0x1c8], setter 0x533c00(hp).
**Runde 2** (`make_fiende2.py` + `fiende.c`, C med fast adresse 0xf16000 → e8d72b2f…, 105/105):
- Oppførsel hver frame mens helten står ved roret: patrulje (> 3000), jage (> 1300), sikte (ladd innen 2000: bredsiden til),
  sirkle (ca. 750), flykte (HP ≤ 30 %). Kurs velges blant 13 retninger etter fri sjø (terrenghøyde, 180–900 foran, 3 spor), rygger når fast.
  Fart/sving settes med setLinearVelocity (vt+0xe0) / setAngularVelocity (vt+0xe4); vz og krenging beholdes.
- Skudd: 3 per bredside, siktet med forhold og spredning, laget i riktig sektor. Omlading 9 s, rekkevidde 2500, ±45°.
- Fiendetreff på skipet ditt: 4 % av maks helse per kule (aldri under 1), FPTR-post. Dine treff: 10 av 100 HP, ild ved ≤ 50 %, synker ved 0.
- Skip helten har styrt, blir aldri fiende. Maks 4 fiender. FNAV-post hvert 2. s (10000·tilstand + avstand i +44).
- skip.ini [fiende]: hp, dmg, avstand, omlading_ms, bredside, aktiv_radius, fart, skade.
- Lukket simulering i emulator (to skip, to sektorer, land, kulebane) kjører den ekte exe-koden.
ANTATT: at PhysX vekker skipet når farten settes, og at bølger/drag i spillet ikke motvirker styringen merkbart.

## 14. Test runde 2 (26.12 09:45) og runde 2b
**Rancor:** «wow. det funka. jeg sank skipet», men skipet ligger lavt til fysikken våkner. **Logg:** 5 FSKY, 6 FPTR, 10 FTRF, SENK; ingen krasj.
Fienden seilte, sirklet (ca. 480–1050) og flyktet ved 30 HP, også over sektorgrensen. Høyden sto låst på −152,0 fra registrering
(9 s mens den seilte), steg etter første treff til ca. −114; spillerens skip ligger på ca. −125. Registrert først på ca. 1030 enheter.
**Runde 2b** (`make_fiende2b.py` → 9983b58a…, 107/107): høyde (glidende snitt av spillerskipets høyde), rett kjøl og gynging settes av
fiende.c hver frame med samme fartskall som før; spillets flytefysikk trengs ikke. FREG-posten har nå aktivt område ([0xdd4888]) i +44.
UKJENT: hvorfor båtens tick først kom på ca. 1030 enheter når området er satt til 2400 (mulig: synlighetsmasken [sektor+0x1c0] i 0x597caa).

## 15. Test runde 2b, og RCs lyd-, brann- og skadesystem for skip (26.12)
**Test 2b:** «fiendeskipet så bra ut»; registrert på ca. 1800 enheter (aktivt område 2400), z −123…−126 mens det seilte. 4 FSKY, 8 FPTR, SENK.
**RC (BEVIST, filer og Main.par):**
- Lydobjekter: CUE_SHIP = SHIP_KEEL_WATER_2_LOOP; CUE_SAIL = SAILS_FLAP, SAILS_MOUNT, SAILS_UNMOUNT, BOOM_MOVEMENT(_STOP);
  CUE_WHEEL = STERRIN_WHEEL; CUE_SHIP_TURN_SPLASH = MEDIUM_SIDE_SPLASH; små/middels/store plask foran og på siden;
  CUES_SHIP_BURN = FIRE_SHIP_L_START/LOOP/END. SHIP_CREAK (31 filer) finnes i lydbanken.
- Skrogdelene SHIP_01_1…6 (de skonnerten bruker) har skadetrinn _D1…_D3.vdf, og egen brann per del (ShipBurn\front/back/left/right_burta*).
- ANTATT: hvordan RC styrer volum/valg etter fart og sving er ikke lest ut av koden; navnene viser inndelingen.
**Uttrekk:** `tools/rc_ship/skip_rc/` (391 filer, 43,8 MB, leser bare RC) → `RCMusket_staging\skip_rc\samlet.bin/.tsv`.

## 16. Runde 3: skrogskade, skipsbrann og seilelyder (26.12)

Bestilling: «fysisk skade på skroget, evt at det brenner … lydeffekter når man seiler». Bygger: `tools/exe_chain/make_fiende3.py` + `fiende.c`
(runde 2b ligger i `fiende2b.c`). 119/119 i emulering/simulering, spilltest gjenstår.

**Skadelag (BEVIST statisk):**
- RCs `SHIP_01_<sone>_D<1-3>.vdf` har egne lag med splintrede hull (`SHIP_DAMAGE_01`, `SHIP_DAMAGE_BURN_01`). `tools/rc_ship/skip_skade/make_skade.py`
  tar ut bare disse lagene, legger dem i samme ramme som skonnertens .chv og 0,5 utenpå skroget -> `ZZ_RCSkonnert_4.wd`. Teksturene er halvert til 2048.
- TW2 har 35 egne effektklasser (type 530) der ressursen er en ren .vdf (AXE, BOTTLE1 ...). `FX_RC_SKADE_<sone><nivå>` er klonet fra AXE.
- Festing: `0x599e50(id, &båt+0x28, 0, båt, 1, 0, 1, -1, 0)`; fx+0xdc = matrise relativt til båten. Varighet -1 = lever til den fjernes (`0x710824`).
- Tegning: effekter og vanlige objekter bruker samme komponentmatrise (comp+0xc) og sektorforskyvning (`0x440f90` / `0x4330e0` -> `0xb096a0`).
- Soner: lokal y > 174 baug, > 82 midtskips, ellers akter; x < 0 -> 1/3/5, x > 0 -> 2/4/6. Hvert skrogtreff øker sonens nivå (1-3).

**Brann:** ship_burn1 / ship_burnB1 ved HP <= 70 / 45 / 25 %, mastrøyk ved 45 %, ship_big_expl ved senking. Slukkes når skipet har sunket 70.

**Lyd:** `tools/rc_ship/skip_lyd/make_skiplyd.py` lager `RCMusket\skiplyd.bin` (72 lyder, 15 grupper). Egen tråd og mikser via waveOut, 22050 Hz stereo.
Styres av fart (vt+0xe8), svinghastighet (vt+0xec), ror (båt+0x32c) og seilføring (båt+0x1dc / +0x1e0). Tones ut når roret slippes eller spillet står.
`skip.ini`: `[lyd] paa=1 volum=70`. Loggpost `LYDA` hvert 4. s (fart + 1000*seil*10 + 100000*(ror*50+30)).

**ANTATT til spilltest:** at .vdf-laget får riktig akseretning på skipet, styrken på brannen, lydbalansen.
Angring: `angre_fiende3.bat` (tilbake til 2b, sletter ingenting).

## 17. Runde 4: skipets helse, grunnstøting og ror-tilstand (26.12)

Rancor: helten skal snu på roret som i RC (bare på RC-skip); skipet skal ta skade av land; helsa skal huskes; ødelagt skip = kjøp nytt; mannskap.
Bygger: `tools/exe_chain/make_fiende4.py` + `fiende.c` (runde 3 ligger i `fiende3.c`). 134/134, spilltest gjenstår.

**Lagring (BEVIST statisk):** alle objekter har et navngitt tekstlager på obj+0x74: sett `0x6234d0(navn, verdi)`, hent `0x6222b0(navn, &tekst)`, frigi `0x401310`.
Det bygges opp igjen fra savegamen i `0x622520` (kalles for enheter, båter 0x7a9ca0, effekter og missiler). Spillet bruker det selv til `_HORSE_ARMOUR_` og `_LAST_BOAT_POS_`.
Skipet bærer `RC_SKIP_EIER`, `RC_SKIP_HP` (4 siffer) og `RC_SKIP_SONER` (6 siffer). Skip med EIER blir aldri fiende, heller ikke etter lasting.

**Støt:** farten faller mer enn 20 på et øyeblikk; måles i 250 ms; skade = (fall - 15) * 0,22, 2-30. Vanlig bremsing er målt til høyst 13 per s (skip_fart.bin).
Skraping: terreng over kjølen i minst 12 i fart = 1 per 1,2 s. Fiendetreff: 3 per kule. Brann ved 30 / 15 %. Helse 0 = vrak: ingen seil, ingen kanoner, brenner.
`skip.ini` `[skiphelse] hp=100 land=100 treff=3`. Loggpost `GRUN`.

**Ror:** RCs `SM_STATE_ShipIdle` = `SHIPS\CREW_WHEEL\ANI_CREW_WHEEL.chm`, 861 bilder. TW2s armbevegelser legges bare på i tilstand 71 (`0x50bc84`).
`tools/rc_ship/mannskap/make_ror.py` lager en ny tilstand (878) som velges når `res1` > 0,5; exe-en setter res1 (helt+0x3f8 -> +0x14c; +0x360 var feil, se §22) bare på RC-skip. Mangler .chm-fila.

**Mannskap (kartlagt):** RCs CREW_* er `PRESETS\CREW_nn.cmp?...\ANI_CREW_*.chm`; TW2s effektklasser støtter `modell?animasjon` (SHORT_BOW).
Butikker: `TwoWorlds2Shops.eco`, `ec.CreateUnitShop`, `ec.AddObjectToShop`, `ec.SetUnitShopCanSell`. UKJENT: hvordan en ny selger plasseres og varelista fylles.
Uttrekk: `tools/rc_ship/mannskap/hent_mannskap_rc.*` (prøvd i PowerShell 7.4 mot et falskt arkiv).

## 18. Runde 5: helten snur på RCs ror (26.12)

`ANI_CREW_WHEEL.chm` (861 bilder) er målt med skjelettet: 0-198 rett fram (løkke, avvik 0,04), 246-328 snur til babord, 328-492 holder, 574-656 snur til styrbord, 672-861 holder.
Alle knoklene finnes i TW2s bindpose. Fem tilstander `SM_STATE_MOD_RCShip*` (874-878) i `ZZ_RCSkonnert_5.wd` (`tools/rc_ship/mannskap/make_ror.py`); bare tillegg i hero.smt og HERO.act.
`make_fiende5.py` (135/135): res1 = 0 ikke RC-skip, 1 rett fram, 2 babord, 3 styrbord, etter båt+0x32c med dødgang 0,14 / 0,06. Feil vei: `skip.ini` `[ror] snu=1`.
Hoftene er flyttet (-1,4; 1,4; 2,7) i .chm-en: RCs rormann står i rattets origo (0; -175,3; 34,9), TW2s helt i (-1,4; -178; 33,5).
HERO.act: length = hele fila, start = -fra * 100/7.

**Mannskap:** TW2s effektklasser tar `.chv?.chm`, ikke `.cmp` (der er alle 356 klassene av type 274, enheter). Figurene må slås sammen til én .chv.
Plassering finnes i RCs `Ship_11_2.cfg` (CREW_CANNON_* er barn av kanonene, CREW_LINES_* av tauene, CREW_STAND/SWEEP/DECK_* fritt på dekk).
Første uttrekk manglet 39 teksturer (navn limt til «TexS0» ble ikke gjenkjent). Rettet; tillegget hentes av `hent_mannskap2_rc.*` (62 MB).

## 19. Runde 6: synlig mannskap (26.12)

- Figurer: `make_mannskap.py` samler kropp, hode og hatt/hår fra RCs CREW_nn.cmp i én .chv per mann (6 stykker) -> `ZZ_RCSkonnert_6.wd`. Teksturer som TW2 har fra før, legges ikke inn.
- Visning: spillets egen liste over frittstående modeller. `0x4591d0(4, "modell.chv?anim.chm", matrise, 0, 0)` -> id; `0x453030(id)` bruker matrisen i posten (liste 0xd6eff4, antall 0xd6eff8,
  100 byte per post: id, modus, matrise +8); `0x451f30(id, bilde)`; `0x4521c0(id)` fjerner. Modus 4 sendes til tegning hver frame i `0x4532c0` (bryter 0xd6ed04 = 1).
  Effekter driver ikke animasjonen selv; derfor denne veien. Verdensposisjon = sektor+0x310 / +0x314 + lokal posisjon.
- `ANI_CREW_CANNON*.chm`: 0-130 sitter klar, 130-417 lader. Bildet følger den virkelige ladetiden per side.
- Ladetid: 10 s uten mannskap, 1 s mindre per mann, 4 s med 6 eller flere (celle 0xf1bdf0). Plassene er fra RCs Ship_11_2.cfg; plass 7-10 er dekksfolk.
- Antall: `RC_SKIP_MANN` på skipet hvis det er satt, ellers `skip.ini` `[mannskap] antall` (standard 4, midlertidig til selgeren finnes).
- `make_fiende6.py`: 143/143. ANTATT: at modellista tåler å brukes fra skipets tikk, og at mannskapet ikke sitrer mot dekket.

## 20. Runde 7: krasj ved ombordstigning i runde 6, tidlig krasjlogger og innkjøring

Observert: spillet krasjet straks spilleren gikk ombord (runde 6, exe 49f47a6a). Ingen ny `kanon_krasj.bin`; siste leste filer `BOAT_GET_UP.chm`, `SWIMMING_IDLE.chm`, `Hint.dds`; ingen `MANN_*.chv` åpnet.

- BEVIST: krasjloggeren ble installert i `leskanon`, etter `c_tick` og lyden i første tikk ved roret. Den kunne ikke fange en krasj der.
- AVKREFTET som årsak: feiljustert SSE, minnevern/opptatt område 0xf16000-0xf1bdf4, navnelageret (0x6234d0/0x6222b0 kjørt ekte i emulator, FREG brukte 0x6222b0 i samme økt), argumentene til 0x4591d0 (kjørt ekte med laster-attrapper).
- UKJENT: selve årsaken. Figurlasteren 0xb04d60 er ikke kjørt ekte.
- Runde 7: `kinst` kalles først av alt i `start()`. Lagring, rormann, mannskap og lyd slås på hver for seg, 6 s mellom. `RCMusket\steg.bin` ('STEG', steg, avslått-maske, ferdig) sier hva som er under prøve; står steget der ved neste start, slås bare den delen av. Avslutter man spillet midt i et steg, regnes det også som krasj. Slett `steg.bin` for å prøve alt på nytt.
- 146/146, exe f5ce17bf.

## 21. Runde 8: krasjen i 0xb1cfdb og vern om grafikkpekerne

Runde 7 i spillet: innkjøringen gikk gjennom (`steg.bin` = ferdig, ingenting avslått), full kamp, grunnstøting (GRUN), krasj etter at roret ble sluppet.

- BEVIST: krasj 0xc0000005 i 0xb1cfdb (setter grafikkparameter), kalt fra 0xb682e4 med `ecx = [0xe44d78] = 0x01010101`. Samme adresse i krasjen 25.12 kl. 23:21 (`[0xe44c84] = 0x01011e08`), altså før runde 3-7 fantes. Pekerne 0xe44c84-0xe44db4 settes én gang i 0xb669xx.
- BEVIST: loggfila het `kanon_k` fordi telleren G_C1 lå inne i filnavnet (KD+0x50). Flyttet til KD+0x5c.
- ANTATT: LOD-fiksen (loadlevelmargin 3000, aktiv siden 25.12 22:43) er utløsende; RC-kanoneffektene kom omtrent samtidig og er ikke utelukket. ANTATT: krasjen ved ombordstigning i runde 6 er den samme.
- UKJENT: hva som skriver 0x01-bytene. (0xb562be, 0x01010101 * maske, er bare fargemasken.)
- Runde 8: krok ved 0xb1cfd0 + sjekk hver tikk. Uleselig peker -> `RCMusket\vern.bin` (0xe44400-0xe44e00, første gang per økt) og siste friske verdi settes tilbake. 151/151, exe b5d8e398.

## 22. Runde 9: feil adresse for heltens tilstandsmaskin (ombordkrasjen)

- BEVIST: krasj 0xc0000005 i vår egen `c_tick` (0xf18155, exe b5d8e398) straks roret ble tatt: `eax = [helt+0x360] = 0xd5f5ffff`, lest på +0x14c.
- BEVIST: tilstandsmaskinen er `helt+0x3f8` (0x53a020: `mov ecx,[esi+0x3f8]` foran 0x89bc80, 47 andre lesere). `helt+0x360` er et annet felt. Feilen kom i runde 4.
- BEVIST: når søppelverdien tilfeldigvis var lovlig, skrev vi 0,0-3,0 inn i fremmed minne hver tikk. Rormannen kan derfor aldri ha virket før runde 9.
- BEVIST: variabelnumrene (navnetabell 0xa3eae2-0xa3ece0): sneak 12, onboat 56, res2 62, res1 63.
- §21 antok at ombordkrasjen var samme krasj som 0xb1cfdb. Det var feil: to forskjellige krasjer.
- Testriggen brukte samme feile adresse. HELT_SM leses nå ut av spillets egen instruksjon ved bygging.
- `steg.bin` har nytt merke (STG2), så innkjøringen går én gang til. 152/152, exe 46faa7e4.

## 23. Runde 10: årsaken til grafikkrasjen og hullene i havet

Rancor: maks synsvidde gir hull i havet, og spillet krasjer når han treffer dem. Runde 9: innkjøringen gikk gjennom, krasj i 0xb1ce64 med `[0xe44c94] = 0x01010101`.

- BEVIST: `.\Renderer\ReflectionsRender.cpp`, RenderWater (0xb64f70): merketabellen 0xe42480 har 0x2000 plasser, én per synlig havbit. Over det meldes "Table overload !" (0xb65e18), men løkka fortsetter: `mov byte [ecx+0xe42480],1` (0xb660b9). Fra bit 10 244 treffes grafikkpekerne 0xe44c84-.
- BEVIST: bare 0x2000 byte nullstilles per bilde (0xb65dac), så biter over det beholder gamle merker og hoppes over i andre runde (0xb660c7) = hull. Begge deler er gjenskapt i emulator med spillets egen kode og 11 000 biter.
- Feilen er i originalspillet. LOD-fiksen og synsvidden gir flere havbiter, men er ikke feilen i seg selv.
- Rettet: tabellen flyttet til 0xf1c000 med 0x20000 plasser (.reloc og SizeOfImage utvidet, bare minne). 5 steder i koden. Vernet fra runde 8 beholdt.
- ANTATT: at hullene Rancor ser er disse. UKJENT: ytelse med maks synsvidde.
- Gjelder også `TwoWorlds2_RCMusket.exe` (uten skip) og bør inn i installeren.
- 162/162, exe 5f473060.

## 24. Runde 11: rormannens plass, forsinkelsen, flimrende skademerker og lyden

Rancor etter runde 10: ingen krasj; skade og animasjon vises. Rormannen står feil, kommer sent i riktig stilling, skademerkene flyter/flimrer i fart, lyden følger ikke fart og sving.

- **Plass.** MÅLT på skjermbildet (kamera og skjelett tilpasset skipets mål, `maal_kamera.py`, `maal_rormann.py`): han står ca. (7; -17) feil i chm-akser, foran rattet mot styrbord. Med TW2s BOAT_IDLE satt han riktig bak rattet (skjermbilder 23.12). ANTATT: BOAT_IDLE har avstanden til roret i hoftesporet; fila er ikke lest (Graphics.wd er for stor for broen). Hoftene i ANI_CREW_WHEEL er flyttet til (5,7; 1,4; -14,5). Nøyaktighet ca. 2-3 enheter.
- **Forsinkelse.** BEVIST: res1 ble først satt etter at han hadde tatt roret, så SM_STATE_BoatSit (sittende) vant første gang. Nå settes res1 = 1 når helten er innen 600 enheter fra et RC-skip, BoatSit krever res1 < 0,5, og overtoningen er 6 i stedet for 14.
- **Skademerker.** BEVIST: festede effekter flyttes av sin egen tikk (0x7106b0: relativ matrise +0xdc * forelderens +0x28), uavhengig av skipets. Mannskapet settes i skipets tikk etter flyttingen og henger ikke etter. `folg()` gjør nå det samme regnestykket rett etter at skipet er flyttet (vt+0xb4 / vt+0xac ved sektorbytte). Avvik < 0,001 i emulator.
- **Lyd.** BEVIST: båt+0x1dc er hvor mye seilet er tatt INN (1 ved stopp, 0 i fart), brukt omvendt før. Bruslaget var mettet av farten, så sving i full fart endret ingenting. Ny styring, målt: 58,5 / 62,0 / 64,9 / 69,3 dB ved fart 30/60/90/130, +9,5 dB ved sving i fart 60 og +4,8 dB i fart 130, med riktig side. Svinghastigheten måles på skipets egen matrise.
- Dataområdet (Data) er flyttet fra 0xf1b300 til 0xf3c000 for å gi plass til kode.
- 167/167, exe a26ac414, ZZ_RCSkonnert_5.wd 5e999a5f.

## 25. Runde 12: rormannens plass, målt på nytt

Rancor etter runde 11: skademerkene er bra. Rormannen står fortsatt feil.

- MÅLT: to skjermbilder med ulik flytting, felles synsfelt, ekte hjørner på rattstativet (kameraavvik ca. 1 piksel, `maal_rormann2.py`). Målt plass (-1,6; 1,2) og (5,7; -14,7) mot innlagt flytting (-1,4; 2,7) og (5,7; -14,5) i chm x/z. Figuren tegnes altså fra båtens nullpunkt, og flyttingen virker fullt ut.
- §24 målte med feil festepunkt (rattbjelken har to trinn, og bjelken foran er en annen) og la inn for liten avstand.
- Ny flytting (1,6; 6,0; -23,3) = RCs ståplass ved rattet. Dekket der er på 6,4; målt nullpunkt i høyden er ca. 0,5, derfor 6,0.
- Kontroll: hendene har radius 5,3-6,4 fra navet når han holder rattet (krans 5,0, håndtak 6,2), og ligger 1 enhet bak rattplanet.
- UKJENT: hvorfor figuren tegnes fra nullpunktet når FollowCarrier (0x539900) legger til (-3; -26; 5).
- Bare ZZ_RCSkonnert_5.wd er ny (276c873d). Exe uendret a26ac414.

## 26. Kanonene ruller (runde 13, 26.12)

Rancor: «Når mannskapet lader kanonen så skyver de den frem og tilbake på dekk i rc. På vår skonnert er den statisk.»

- BEVIST: RCs lademann skyver med fast grep i bilde 375–396. De tre ladeanimasjonene er like der (avvik 0,07). Hendene flytter seg 15,07 enheter, så kanonen må stå 15,07 inne ved bilde 375 og ute ved 396. Ved lading (284–308) står han rett foran munningen på en kanon som er trukket så langt inn.
- ANTATT: selve rekylen (bilde 150–166) er vår egen kurve. RCs kode for kanonens flytting ble ikke funnet. 150 er valgt fordi mannen da er ute av banen.
- `KANON.chv` + `ANI_KANONREKYL.chm` (wd_6, `mannskap/make_kanon.py`): skipets egen kanonnode, to bein. Løp og lavett ruller, kulehaug og dekksbolter står, de to tauene strekkes mellom.
- Exe (`make_fiende12.py`, 183/183 PASS): `kanoner()` tegner 6 kanoner på hvert RC-skip (mitt, fiendens, parkerte), opptil 6 skip. Samme bilde for mann og kanon (`ladebilde`): mannen hopper unna på 150 ms, resten følger ladetiden, forskjøvet etter salven (200 ms per kanon). Uten mann ved kanonen ruller den likevel.
- Skipet (wd_1, `build_var.py` skonnert): kanonene er ute av den synlige modellen, kollisjonen deres er uendret. Flyttet for å gi fri bane: haug 148 og 151 (opp på storluka), gangspill 172 (bak formasta), haug 146, tønne 154, to taukveiler. Storluka senket 1,3. `sjekk_rekyl.py`: bare hjulene går litt ned i lukekanten, og taubiter så vidt borti to av kanonene.
- Dekksmann 8 og 10 flyttet. Nr. 10 (kosten) sto inni gangspillet.
- Den nye skipspakka må brukes sammen med ny exe: med eldre exe har skipet ingen synlige kanoner.

### 26b. Krasj ved skonnerten (runde 13b, 26.12)

- Symptom: spillet krasjet hver gang Rancor nærmet seg en skonnert. Krasjlogg: 0xb964d0, lesing av ugyldig adresse, i lasteren for animasjonsspor (0xb96300).
- BEVIST: et bein i .chm har `ChildCount`, og underbeina har nummer 0..ChildCount-1. Alle 157 originalfiler vi har følger regelen. `ANI_KANONREKYL.chm` fra runde 13 brøt den (Hips 3/1, Spine 1/0), fordi `make_kanon.py` fjernet bein uten å rette tallet. Lasteren åpner bein som ikke finnes, logger det og leser videre uten å stoppe.
- Rettet: alle beina står, bare sporene til Hips og Spine er byttet. Strukturen er lik `ANI_KANON1.chm`, som virker i spillet. `make_kanon.py` stopper nå hvis regelen brytes.
- Runde 13-testene fanget det ikke: emuleringen later som modellene lastes og leser aldri selve .chm-fila.

## Neste: fiendeskip i nabosektor (plan, Rancor 26.12 23:29)
Ønske: når spilleren seiler inn i en sektor, skal det være en sjanse for at et fiendeskip dukker opp i en nabosektor, men ikke i sektoren bak.
- Kjent: sektorbytte (vt+0xac), naboer i sektor+0x290/294/298/29c, baugretningen fra båtmatrisen (+0x28). Skip laget med `Create RC_SKONNERT_01` får fiende-styringen (c_ai).
- UKJENT, steg 1: funksjonen `Create` (0x74c4b0) bruker for å lage objektet, slik at det kan lages i en valgt sektor og på en valgt posisjon.
- Deretter: velge et punkt på vann ved kanten som vender mot spilleren, rydde bort skip langt bak, og lese skip.ini `[fiendeskip]` sjanse / maks / pause.

## Runde 16: fiendeskip i nabosektor og fjerning av sunkne skip (27.12)
- BEVIST (statisk): `Create` (0x74c4b0) kaller `0x8f6d10(lag, navn, x, y, z, 0, 1)`, som kaller sektorens metode `0x59b250(navn, x, y, z (float), 0, 1, -1, 1)` (thiscall, ret 0x20) på `[lag+0x70]`.
  `0x59b250` sjekker at punktet ligger i sektoren (0..[+0x25c], 0..[+0x260]), og gjør z = 0 om til bakkehøyde (0x587f00). Vi kaller den direkte med nabosektoren som `this`.
- BEVIST (statisk): `CBoat` vt+0x90 (0x7aa8a0) fjerner skipets underobjekter og kaller grunnklassens 0x709370. Den setter flagg 0x10 og tar objektet ut av sektoren; det er samme kall som `los()` bruker på effekter.
- Koden (`fiende.c`, `nabofiende`, `fjern`, i egen del `.t2` på 0xf14240 fordi C-området var fullt): ved sektorbytte mens du står ved roret. Naboer med retning mot baugen ≥ −0,3. Plassen er naboens kant mot deg, 700 inn, sidelengs 0 / ±900 / ±1800. Det må være sjø i fem punkter (høydekartet lastet, terreng < flytehøyden − 120), og minst `min_avstand` fra deg.
  Skip som aldri ble fiender og ligger mer enn 1,5 sektor unna, fjernes. Sunkne fiender fjernes `fjern_sunket` s etter senking.
- skip.ini `[fiendeskip]`: sjanse 30, maks 3, pause 30, min_avstand 1600, fjern_sunket 20. Loggen ligger i `RCMusket\fiendeskip.bin` (FNSK, 16 × 6 int: tid, kode, nabo/antall, x, y, z).
  Koder: 1 maks, 2 pause, 3 sjanse, 4 ingen nabo foran, 5 laging ga 0, 6 ingen sjø, 7 sunket fjernet, 8 laget, 9 ryddet.
- Emulator: 216/216 (make_fiende16.py). ANTATT: at det går trygt å lage og fjerne objekter midt i båtens tikk i spillet.
- **16b, vannsprut (RC):** RCs kode (0x91e260–0x91e546) fester plaskeffekter ved knutene `WATER_01`, `WATER_LEFT`, `WATER_RIGHT` og `WATER_BACK` i skrogmodellen. Mangler en knute, brukes en reserveplass regnet fra skipsmålene (BEVIST).
  Knutene i SHIP_01.vdf (y opp, z forover): baug (0; 0; 144,87), sider (±30,10; 0; 97,96), akter (0; 0; −149,72). I båtens ramme (cfg − O) blir det (−1,6; 296,87; −28,5), (−31,7 / 28,5; 249,96; −28,5) og (−1,6; 2,28; −28,5).
  Effektene er FX_RC_SPRUT_BAUG / _V / _H / _AKTER (TT_FIRE1-kloner) med `SHIP\splash1`, `splashLeft`, `splashRight` og `splashBack` konvertert med `twx.prt.rc_to_tw2`. Teksturen FIRE_NEW\FIRE_FLAMES.DDS er lagt på egen sti, `RC\SPRUT_FIRE_FLAMES.DDS`, så TW2s egen ikke byttes ut.
  Fest/løs: `sprut()` i `kanoner()` for hvert RC-skip. Den slås på over 35 i vannrett fart og av under 20. En effekt som er brent ut, festes på nytt. ANTATT: vannlinja (vdf y 0 = cfg z 0), og hvordan RC skalerer spruten etter fart (ikke lest).
  Emulator 222/222.

## Runde 17: kameraet om bord (27.12, Rancor: «fritt kamera rundt skipet», nå «for nært»)
- BEVIST (statisk): om bord bruker TW2 `cam.mount.*` (0xd718f8–0xd7191c: FOV 55, zoom.min 30 …) og maks zoom fra `interface.Camera.BoatZoomMax` (0xd71758 = 100, lest i 0x4e48e9). Blikkhøyden er `interface.Camera.AddZOnBoat` (0xd71788 = 48). Ingen av TW2s .con-filer setter dem.
- RC: `camera.Ship.OffsetZ 25`, `MaxZoom 20` (dm) i autoexecCommon.con, men det er heltens kamera. RCs seilekamera i koden er ikke lest.
- fiende.c `start()` skriver skip.ini `[kamera]` avstand (350) og hoyde (60) til de to variablene. Emulator 224/224.
- UKJENT: om kameraet trekkes inn av kollisjon med rigg og seil, og om omdreiningspunktet bør være skipets midte i stedet for helten (krever endring i kamerakoden).
- **17b** (Rancor 12:52: «musehjulet setter vinkel på kanon nå; piltastene opp og ned til kamerazoom»). Ved roret på et RC-skip settes `cam.mount.zoom.min` (0xd71918) og `BoatZoomMax` (0xd71758) begge til kz, så zoomen låses der (ANTATT at TW2 da holder kameraet på kz).
  Pil opp/ned flytter kz med 250 enheter/s innenfor 60–`avstand`. Når du går fra roret, får spillet tilbake sine egne verdier (30 / 100).
  skip.ini `[kamera]`: avstand 350, start 250, hoyde 60, fart 250, tast_inn 38, tast_ut 40. Emulator 227/227. UKJENT: om TW2 også bruker piltastene til noe ved roret.

## Undersøkelse: RCs skips-HUD i TW2 (27.12, uten PC)
- BEVIST (filer): RCs HUD er grensesnitt-partikler i `Interface\GameInterface.dat`, samme format som TW2s (begge har `Particles\Interface\...` og `progress…texture/coords`).
  Skips-delene er `Particles\Interface\Screen\ShipBars{BKG,HPHull,HPSails,HPCrew,Flag,Attitude}.prt`, `ShipCannonAngle0–6.prt`, `ShipAmmoType0–3(_Current).prt`, `ShipIcon(WindDir).prt`, kompass `Dialogs\CompassShip/CompassNorthShip/CompassDirWind.prt`, bakgrunn `HUD_BkgShip1–3.prt`,
  skipsstatus `Interface\ShipStatus\*.prt`. Filene og teksturene ligger lokalt i `/home/claude/icons/rc2/x` (Particles/Interface, Textures/PARTICLES/INTERFACE: Progress_Ship2.dds, ship_icon.dds, _TMP_Mockup_ShipStatus.dds).
- Det som styrer dem (hvilke som vises, fylling av stolpene, vinkeltrinn) er RCs exe-kode. TW2s exe har ingen slik kode.
- Veier: (A) tegne RC-partiklene selv fra fiende.c hver frame på faste skjermplasser. Krever en TW2-funksjon som tegner en grensesnitt-partikkel på en gitt plass. UKJENT. 0x459be0 er markør/sikte-tegningen og er allerede omkoblet (jmp 0x67f8e8).
  (B) gjenbruke TW2s egne stolper, for eksempel hestens HP/utholdenhet, som vises om bord (TW2 regner båten som «mount»), og fylle dem med skipets helse og omlading. UKJENT om de vises om bord.
- Neste steg: finn hvordan TW2 tegner én `progress`-stolpe og kompasset fra GameInterface.dat (avgrenset disassembly), og prøv (B) først fordi den er billigst.

## Runde 18: RCs bredsidehjul som HUD (27.12, installert 19:08)
- BEVIST (statisk): TW2 tegner HUD-stolper med `0x807cd0` (thiscall hud; skjermrekt int[4], tekstur, uv-rekt int[4] i teksturpiksler, coords-tabell {?, data, antall ≤ 0x12}, start, andel). Kalles fra HUD-tegningen 0x80cf..0x80d1.. (helt, hest).
  Tekstur lastes med `0x968dd0(sti, 0, 0, 1)` (sti med `Textures\`). Coords tolkes av `0x8124d0(&streng, skala, tabell)`, der strengen har lengde på +9 og tegn fra +0xd. Formatet er det samme i TW2 og RC (`x0,y0 x1,y1 prosent …`).
  Rekta kommer ellers fra dialogkontrollene (+0x24..+0x30).
- RC (GameInterface.dat): `progressship1left/rightcoords` er buene for omlading på hver side (HUD2.dds 264,504,524,764). `progressshipbars{hull,sail,crew}hp` er stolper (DIALOGS.dds 940,688… 12×6).
  Hjulets bakgrunn er HUD2.dds 0,0–362,362, og fyllringen sitter ca. (35, 42) inne i den.
- Koden: krok 0x80d0b4 → `hudstub` → `c_hud(hud)` (del `.t3` på 0xf0e300). Ved roret på ditt RC-skip tegnes hjulet, venstre og høyre omladingsbue (fra G_COOLL/G_COOLR og G_LADE), skrogstolpe (helse) og mannskapsstolpe (antall/6).
  Teksturene `Textures\Interface\RC_HUD2.dds` og `RC_DIALOGS.dds` ligger i ZZ_RCSkonnert_1.wd. skip.ini `[hud]`: paa 1, x 88, y 72 (prosent av skjermen), storrelse 260 (piksler ved 1080 linjer).
- Emulator 235/235 (de tre TW2-funksjonene erstattet med opptak). Hovedområdet for C-koden er nesten fullt: 27104 av 27136 byte.
- ANTATT: at coords-punktene er i piksler på skjermrekta med skala 1. At kroken nås hver frame også om bord. Rekkefølgen på tegningen (over eller under TW2s egne elementer) er UKJENT.
- **18b** (Rancor 19:38: «HUD ER HELT FEIL», skjermbilde: et stort svart felt dekket nedre høyre del av skjermen, med hele HUD2-teksturen i hjørnet). Årsak (BEVIST): coords-skalaen. Spillet gir tolkeren `1/ProgressCoordsScale` (0x8173f4: standard 100, 1/N ved 0x81741b), så punktene blir andeler av skjermrekta.
  Vi ga 1, og da ble flatene 100–362 ganger for store. RC har N som femte tall i texture-linja (259 for ringene, 100 for stolpene). Nå 1/362, 1/259, 1/259, 1/100, 1/100.
  Plasseringen: hjulets hjørne havnet ca. (2090, 870) på 5120×1440 (skjermbildet halvert), ikke ved 88 %/72 %. HUD-rektet (+0x24) er altså ikke hele skjermen.
  `RCMusket\hud.bin` (HHUD) logger nå hud-rektet, heltestolpens rekt (+0x2d8), hestestolpens rekt (+0x2fc), hjulets rekt og teksturstørrelsene. ANTATT: at det svarte var del av de for store flatene, ikke manglende gjennomsiktighet.
- **18c** (Rancor 19:54: «den registrerte kanonskuddene mine, men ser fortsatt ikke bra ut». Skjermbildet viser riktig størrelse, men en svart firkant midt på skjermen). Fra hud.bin (BEVIST): HUD-rektet er (0, 0, 2560, 1440), men heltens helsekule (+0x2d8) er (4778, 1188, 4906, 1420).
  Tegningen skjer altså i ekte skjermpiksler, og HUD-rektet er ikke referansen. Hjulet står nå til venstre for helsekula med bunnen i flukt. skip.ini `flytt_x` / `flytt_y` (piksler ved 1080 linjer) erstatter x / y.
  Den svarte firkanten: RCs HUD2.dds og DIALOGS.dds er ukomprimert A8R8G8B8. De pakkes nå som DXT5 med alfa (ANTATT årsak: at TW2s HUD-tegning ikke tar alfa fra det formatet). Emulator 235/235.

## Runde 19: TW2s egne HUD-elementer viser skipet (27.12)
- Rancor tok selv bort runde 18 (angre-skriptet: exe 17b, pakke 16b). Runde 18 er fjernet fra kildene: ingen krok på 0x80d0b4 og ingen RC-HUD-teksturer i pakka. Pakka bygges igjen med samme innhold som 16b.
- BEVIST (statisk, 0x80ce40–0x80d0b4): TW2s HUD-tegning leser tallene inn i lokale variabler og tegner så med 0x807cd0.
  Heltens helsekule (+0x2d8) bruker [esp+0x30] / [esp+0xc] (nå/maks, [esp+0x40] velger tekstur). Manaen (+0x2e8) bruker [esp+0x34] / [esp+0x10]. Hestestolpen (+0x2fc) bruker [esp+0x3c] / [esp+0x18]. Alle tegnes bare når nå og maks er > 0.
- Kroken 0x80ceeb (`mov ecx,[esp+0xc]; test ecx,ecx`) → `hudstub` → `c_hudv(&lokale)`. Ved roret på ditt RC-skip settes helse til my.hp / c_shp, og hesten til kanonvinkelen (G_ELEV mellom KEMIN og KEMAX, 1–100 %). Bare det som tegnes endres.
  skip.ini `[hud] paa`. Emulator 234/234. ANTATT: at hestestolpens tekstur er lastet også uten hest.
- **19b** (Rancor 22:15: «den tegner ut fra hvordan høyde kanoner har, men skipet brenner og er fullt av hull og viser full helse»). BEVIST (0x8044a5–0x8044f5, 0x80cbd0–0x80ce84): hud+0x530 = helt+0x1c4, hud+0x538 = helt.0x4fe960(), hud+0x544/0x548 = helt+0x1d8/0x1d4.
  Den røde kula er +0x2c8 i to lag: tekstur +0x344, andel max(0, [esp+8] − [esp+0x2c]) / [esp+4], og tekstur +0x348. Her er [esp+4] = maks, [esp+8] = nå og [esp+0x2c] = delgrense.
  +0x2d8 var en annen stolpe. c_hudv setter nå L[1] / L[2] / L[11] (skipets maks og nå, delgrense i samme forhold som heltens) og lar +0x2d8 være. Emulator 235/235.
- **Testlogg 27.12 22:32:** `fiendeskip.bin` viser 4 forsøk. Ett skip ble laget i nabosektoren øst (x 700, y 3520, z −247), ett forsøk stoppet på land (kode 6), to ble nei på sjansen. Det krasjet ikke.
  I `filelog.txt` ble sprut-.prt-ene lest 3881 ganger (baugen 1611): effektene brenner ut på brøkdelen av et sekund og ble festet på nytt hver frame.
- **19c:** ny festing av sprut tidligst skip.ini `[sprut] intervall` ms (500) etter forrige på samme punkt. sprut() og sprutbort() er flyttet til `.t3` (hovedområdet 26656 / 27136). Emulator 236/236.

## Runde 20: helten kan dø om bord (27.12)
- Testlogg 22:31 (`kanon_slutt.bin`, FPTR-poster: skipets helse i felt 10): skipet ble truffet 47 ganger, og skrogets helse gikk 33 → 0 og ble stående på 0. Heltens helse ble stoppet på 1 av `c_hit` (`if(i<1) i=1`), så helten kunne aldri dø.
- BEVIST (statisk): 0x513000 (thiscall, ingen argumenter) er spillets død for en enhet. Den gjør skade = resten av helsa med 0x5357f0 og kaller vt+0x110. Spillet bruker den selv i 0x51a0d1 når helsa når 0.
- `c_hit`: tar treffet resten, kalles 0x513000(helten). Ellers SETHP som før. Emulator 236/236 (helten med 8 i helse dør én gang av treffene, helsa blir 0).
- UKJENT: om skipets 0 i helse også skal senke skipet ditt (det skjer ikke i dag).

## Runde 21: ditt skip synker (27.12)
- Rancor: helten og skipet skal ha hver sin helse. Helten kan fylle opp med drikk og magi, skipet skal etter hvert repareres på et skipsverft.
  Skjermen viser allerede skipets helse ved roret og heltens ellers (runde 19b). Selve helsen var hele tiden adskilt: `D->my.hp` for skipet og helt+0x1c4 for helten.
  Kanontreff på skipet tar fortsatt `[fiende] skade` % av heltens helse.
- `senkeget()` (.t3) i `c_tick` for ditt skip. Ved helse ≤ `[skiphelse] synk_ved` (0) og `synk=1` merkes skipet sunket, og helse 0 lagres.
  Helten tas fra roret med spillerens egen avstigning 0x52c7c0 (thiscall, ingen argumenter; går via kant-sperra 0xf10100).
  Skipet synker som fiendene: eksplosjoner de første 6 s, ned 330 og krengning de første 9 s. Det fjernes etter `[fiendeskip] fjern_sunket` (20 s). Mannskapet fjernes, og ingen nye mannskapsoppgaver gis.
  Branner og røyk følger fortsatt skipet. Det gamle «vraket» (firte seil ved helse 0) er erstattet.
- Emulator 240/240.
- NB: skipet Rancor seilte i testen 22:31 har helse 0 lagret (FPTR-postene). Det vil synke med en gang det lastes.
- UKJENT: hvordan helten lander i vannet ved avstigning fra et synkende skip, og om kant-sperra kan stoppe avstigningen. Den prøves da på nytt hver frame.
- **21b** (Rancor 23:19: «helsen vises feil, skipet sank ikke, helten gikk fra roret etter masse skade, prøvde ta kontroll på nytt så krasjet spillet»).
  Logg: skipets helse 33 → 0 over 12 treff. Skipet ble merket sunket, og «ditt skip fjernet» (kode 10) kom 20 s etter. kanon_krasj.bin: c0000005, kall til adresse 0, returadresse 0x7abdca, altså båtkoden (`call [vt+0x2c]`) på et fjernet objekt.
  Årsak til at det ikke sank (BEVIST): parkeringa 0x7abd38 → 0xf10000 fryser skipet når ingen står ved roret (raiseBodyFlag 0x7e). Farten vår ble derfor borte.
  Nå kalles spillets tining 0x7079c0(båt, 0) hver frame mens skipet synker. Kroken vår 0x7abd4d ligger etter parkeringa i samme tikk.
  Skipet fjernes ikke lenger. Det blir liggende 330 under (eller tines ikke etter 60 s), og parkeringa fryser det der. Tar helten roret på et sunket skip, tas han av med en gang. Emulator 242/242.
- **Runde 22** (Rancor 23:33: «nå sank den. fjern crew når skipet blir ødelagt. health bar viser ikke helsen til skipet fortsatt. Jeg tror vi stryker det … holder med visuelle indikatorer»).
  Synkingen er BEVIST i spillet. Mannskapet (mid[0..9]) fjernes med `mannbort()` i det skipet ødelegges. Helsekula viser alltid heltens helse (byttet av L[1]/L[2]/L[11] er fjernet).
  Hestestolpen = kanonvinkelen beholdes. Skaden på skipet vises med skadelagene. Emulator 242/242 (mannskap [3,6,9,12] → alle 0).

## Runde 23: roret sperret i skipskamp (27.12)
- Spillerens avstigning (kommando 0x1b, `0x52e2c5: call 0x52c7c0`) går nå via `avstub` → `c_avstig(helten)`. Kant-sperra (0x52c7c0 → 0xf10100) gjelder fortsatt etterpå.
- Kamp = et levende fiendeskip med tilstand 1, 2 eller 4 (3 = flykter teller ikke), eller treff på skipet ditt de siste `[kamp] ro_sekunder` (8, `D->tkamp` settes i c_hit).
  Da skjer ingen avstigning, bare klikket `RCMusket\dry.wav` (PlaySoundA, som kant-sperra). `sperr_roret=0` slår det av.
- Tvungen avstigning når skipet synker (senkeget) kaller 0x52c7c0 direkte og sperres ikke. Emulator 246/246.
