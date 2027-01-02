# Status – skip, kamp og handler (oppdatert 28.12.2026, kveld)

Kort oversikt over hva som er installert og virker. Detaljer per runde står i
`rc-fiendeskip-kartlegging.md` (skip, kamp, HUD, til og med runde 23) og `rc-vendor-kartlegging.md` (handler, kanonkuler, kamera, mannskap, runde 24–29f).
BEVIST = testet i spillet eller bevist i koden. ANTATT = ikke bekreftet.

## Installert nå

| Fil | Versjon |
|---|---|
| `TwoWorlds2_RCMusket_Skonnert.exe` | runde 29f (`tools/exe_chain/make_fiende17.py`, kilde `fiende.c`, 278/278 tester) |
| `RCMusket\skip.ini` | runde 29 (`[mannskap] start/maks/kontrakt`, `[kanonkuler]`, `[handel]`, `[kamp]`, `[skiphelse]`, `[sprut]`, `[hud]`, `[fiendeskip]`; ingen `[kamera]`) |
| `WDFiles\Mods\ZZ_RCSkonnert_1.wd` | 16b (skip, lanterner, sprut, skadelag) |
| `WDFiles\Mods\ZZ_RCVendor_1.wd` | vendor9 (`tools/vendor/make_vendor.py` + `prisjuster.py`): Shipwright, Cannonballs (x100), Crew Contract (x5), RC-ikoner, priser ca. 250/1000 |

Hver runde har en `angre_rundeNN.bat` i spillmappa (og `angre_vendor9.bat` for prisene). Den flytter de nye filene til
`RCMusket_backup\Skonnert_rundeNN` og legger tilbake forrige runde fra `..._inst`. Ingenting slettes.

**Installeren** (`installer.py`, `twx/`) bygger nå hele modden fra spillenes egne filer (28.12):
`ZZ_RCMusket.wd` (muskett, pistoler, ferdigheter og rorgrepet som før lå i `ZZ_RCSkonnert_5`), `ZZ_RCPirat_1.wd`, `ZZ_RCVendor_1.wd`,
`ZZ_RCSkonnert_1/2/3/4/6.wd`, exe-en fra runde 29f, `skip.ini`, `skiplyd.bin` og `kanon.wav`. Kontrollert med `tests/run_build.py`:
alle filer i alle pakker er byte-like med det som er installert, med ett unntak: `ZZ_RCVendor.par`. Den håndinstallerte handleren
var klonet fra World Merges `TwoWorlds.par`. Installeren bruker spillets egen, så handleren får spillets vanlige handler-stats (helse o.l.).
Priser og varer er de samme. `tests/run_install.py` installerer og avinstallerer rent.
Merk: installeren skriver pakker med samme navn som de håndinstallerte (overskriver med samme innhold), og Avinstaller fjerner dem.
`ZZ_RCSkonnert_5.wd` skrives ikke lenger. Ligger den igjen, er innholdet det samme som i `ZZ_RCMusket.wd`.

## Spillets skip og kamp – hva virker (spilltestet)

### Ditt skip
- Skonnerten fra RC kan seiles (`Create RC_SKONNERT_01`), med lanterner, vannsprut, skadelag, brann og røyk.
- Bredsider med venstre/høyre museknapp, 3 skudd per side. Musehjulet setter kanonvinkelen; hestens fartsstolpe viser den.
- **Kanonkuler (25):** hver bredside bruker 3 kuler. En pakke «Cannonballs (x100)» tas fra inventaret når magasinet er tomt. Ingen kuler = tørt klikk. Den blå kula i HUD-en viser magasinet ved roret (25b). BEVIST.
- **Mannskap (29):** skipet starter tomt. Ved roret blir «Crew Contract (x5)» til 5 mann om bord, opptil 12. Uten mannskap ingen salve. Treff fra fiender: 30 % sjanse for at én mann dør. Antallet lagres på skipet. BEVIST (kontrakter og salve).
- Skipet synker ved 0 i helse. Helten tas av roret også på åpent hav (29b, forbi kant-sperra). BEVIST. Mannskapet fjernes (22). BEVIST.
- Ditt sunkne skip blir liggende på bunnen. Å fjerne det krasjer spillet (21b og 29e, 0x7abdca). Senere: skipsreparatør.
- Du kan ikke gå fra roret i skipskamp (23), med tørt klikk. BEVIST.
- Kameraet ved roret er spillets eget (TW2 + Pirat-DLC). Alle kameraforsøk (runde 26–27 og 30–31) er strøket etter Rancors beslutning 29.12; kameraet røres ikke.
- Tab (Pirat-DLC) setter skipet ut i vannet. «Hold S i 3 s» er fjernet (26).

### Fiendeskip
- Når du seiler inn i en ny sektor, kan et fiendeskip dukke opp i en nabosektor (ikke bak deg), høyst 3 samtidig. BEVIST.
- Sunkne fiendeskip fjernes etter 20 sekunder.
- Går du fra roret, eller synker skipet ditt, flykter fiendene uten å skyte (29c), holder seg flytende (29d) og fjernes når de er utenfor rekkevidde (29e/29f). BEVIST (29c/29d); 29f venter på test.

### Handler
- `Create RC_SHIP_VENDOR` lager «Shipwright». Space mens han er i siktet åpner handelsvinduet. BEVIST.
- Han selger Cannonballs (x100) og Crew Contract (x5) med RC-ikoner (butikktype 50, pristype 91/92, innholdsflagg 1 i par-fila). BEVIST.
- Prisene er ca. 250 og 1000 (vendor9). BEVIST.

## Kjente problemer

- **LOD-fiksen krasjer Bayan.** `parameters\AutoexecGame2.con` med loadlevelmargin 3000 / unloadlevelmargin 4000 gir gjentatt lasting og krasj i Bayan, også i vanlig TW2 (BEVIST 28.12). Fila ligger i `RCMusket_backup\lod_fiks\`.
- **Steam må være innlogget.** Uten innlogging bruker spillet den tomme profilen `default`, lagringene vises ikke, og spillet krasjer ved avslutning. Ikke modden (28.12).
- Små ikoner i inventaret: ikke vendor-pakka og ikke exe-en (testet). Lagt til side.
- De gamle testpakkene for RC-øya ligger fortsatt i Mods: `ZZ_RCIsland_test*.wd` og `ZZ_RCIsland_7_PHXFIX_test.wd`.
- Test-exe-ene `TwoWorlds2_test_*.exe` i spillmappa flyttes bort med `fjern_exittest.bat`.
- Krasjloggen skrives til `RCMusket\kanon_krasj.bin`, fiendeloggen til `RCMusket\fiendeskip.bin`.

## Arbeidsliste

1. **Test 29f:** flykter fienden videre og forsvinner når du er senket, uten krasj?
2. **Installeren**: alle pakkene er med (se over). Gjenstår: bygge installer-exe-en (GitHub Actions) og teste den på PC-en
   mot de ekte spillmappene, ikke bare mot testmappene her. Når en runde endrer en pakke, må oppskriften i `twx/recipes/` oppdateres også.
3. **Vise antall mann i HUD-en**, som kanonkulene.
4. **Proviant (rations):** mannskapet trenger mat og forlater skipet uten, som i RC.
5. **World Merge og editoren**
   - Tilgang til mappa `tw shit` på skrivebordet. Se hvordan quester og steder er laget.
   - `campaign_mod.WD` (Sedatistans kart) viser formatet: `Levels\Config\*.txt`, `.lnd` og `Quests\*.qtx/.dat/.lan`.
6. **Opprydding:** flytt `ZZ_RCIsland_test*.wd` og `ZZ_RCIsland_7_PHXFIX_test.wd` ut av Mods, med en angre-fil.

## Senere

- **Skipsreparatør** (Rancor 28.12 22:06): en figur ved en dokk tar 5000 gull. Da flyttes det samme skipet (ikke et nytt) fra bunnen til dokken han står ved, med full helse, og det kan styres igjen.
- Faste steder og props i uferdige områder, så nye quester (`.qtx`) og en fast handler i en havn med ekte dialog.
- Raven's Cry: open world med fri seiling mellom øyene. Krasjfiksen for RC: `docs/rc-krasjfiks.md`.

## Installerens oppskrifter (28.12)

| Pakke | Oppskrift | Bygget fra |
|---|---|---|
| rorgrep (i `ZZ_RCMusket.wd`) | `twx/recipes/ror.py` | `tools/rc_ship/mannskap/make_ror.py` |
| `ZZ_RCPirat_1.wd` | `twx/recipes/pirat.py` (+ `fk.py`) | `tools/pirat/make_pirat.py` |
| `ZZ_RCVendor_1.wd` | `twx/recipes/vendor.py` (+ `data/static/count_*.png`, tallmerkene på ikonene) | `tools/vendor/make_vendor.py` + `prisjuster.py` |
| `ZZ_RCSkonnert_1.wd` | `twx/recipes/skonnert.py` (+ `phsfile.py`, `phxprim.py`, `data/skonnert_deler.tsv`, `data/skonnert_vant.json`) | `fase2d_kjor/build_var.py … skonnert` + `fase2a/convert_2a.py`, `cand_sails_2a.py` |
| `ZZ_RCSkonnert_2/3.wd` | RC-filer uendret (`data/ship_textures.json`) | `fase2d_kjor/lag_skonnertpakke.py` |
| `ZZ_RCSkonnert_4.wd` | `twx/recipes/skade.py` | `skip_skade/make_skade.py` |
| `ZZ_RCSkonnert_6.wd` | `twx/recipes/crew.py` (`make` + `kanon`) | `mannskap/make_mannskap.py` + `make_kanon.py` |

`tools/local_sources.py` sier hvor de nye kildene ligger i arbeidsområdet, og `tests/make_fake_games.py` legger dem i testspillmappene.

## Opprydding 29.12

- Runde 30, 30b og 31 (skipskamera: frikameraet `cam.mode 1`, så kameraets omstart med høy `BoatZoomMax`) virket ikke i spillet og er strøket (git revert). Exe-en bygges igjen byte-likt til 29f (eb152734…), og 29f er installert på nytt, med `skip.ini` uten `[kamera]`.
- `rydd_opp_2912.bat` i spillmappa flytter gamle angre-filer, testfiler, uttrekkshjelpere (`hent_*`, `manifest_*`, `mannskap*_indeks.tsv`), `RCMusket_staging`, gamle logger i `RCMusket` og øy-testpakkene `ZZ_RCIsland_*` til `RCMusket_backup\opprydding_2912`. Ingenting slettes; `angre_rydd_2912.bat` i samme mappe legger alt tilbake.

## Navn på exe-en (29.12)

- Exe-en heter `TwoWorlds2_ExpandedWorld.exe` fra nå av, både den installeren lager og den vi tester med. Den erstatter `TwoWorlds2_RCMusket.exe` og `TwoWorlds2_RCMusket_Skonnert.exe`. Installeren fjerner den gamle `TwoWorlds2_RCMusket.exe` ved oppdatering, fordi den står i en eldre `install.json`.
- Nye testrunder legges inn som `TwoWorlds2_ExpandedWorld.exe`, med sikkerhetskopi i `RCMusket_backup\<runde>_inst`.

## Shipwright: butikken bare med interact-ikonet (29.12, interact1)
- Feil: space åpnet Shipwright-butikken hvor som helst nær ham. Markørsjekken (0x4f6b2f/0x4f6bff/0x4f6d26 -> 0x4f1230 -> 0x6572d0 -> c_tale) går gjennom alle enheter nær helten, ikke bare den med ikonet.
- Spillet legger valgt mål (den med interact-ikonet) i `[0xddbf90]` (0x4f788e, fra kandidatlista 0xd71d44 +8), handlingen i `[0xddbe90]`.
- c_tale åpner nå bare når `[0xddbf90]` er handleren. vendor.bin har nye felt mal, akt, nnei (avviste trykk).
- Exe 3e82cae2…, 283/283 PASS. Backup og angre: `RCMusket_backup\interact1_inst\angre_interact1.bat`.
- Bekreftet i spillet av Rancor 29.12 kl. 21.50: butikken åpnes bare med interact-ikonet.

## Plasseringsmodus, steg 1 (29.12, plass2)
- Numpad (NumLock på): 0 av/på, 4/6 katalog, 8/2 avstand (25), 7/1 drei (4/256 = 5,6°), 9/3 høyde (10), 5 plasser, desimal angre (de 8 siste).
- Forhåndsvisningen er et ekte objekt fra 0x59b250 foran helten. Funnet: 6. argument til 0x59b250 er retning i 1/256 omdreining (int · π/128, 0x59b414); z = 0 gir bakkehøyden (0x587f00); x/y utenfor sektoren går til nabosektoren (0x56e680).
- Katalog i skip.ini [plassering] (par-klasser: PHX_-props, SHOPKEEPER, CITIZEN, RC_SHIP_VENDOR). Statiske TW2-modeller (hus, trær) og RC-props er ikke par-klasser; de trenger egne klasser (senere steg).
- Logg: RCMusket\plassering.bin, post 'PLAS' (type 1 plassert / 2 angret, klasse, sektor, opphav, x, y, retning, høyde, avstand, heltens posisjon og retning, 96 byte av objektet).
- Koden ligger i ny del .t4 på 0xf0d400–0xf0e000 (ledig hull i reloc-tabellen, som er ubrukt: katalog 5 har størrelse 0).
- Exe a3225f2f…, 292/292 PASS. Angre: RCMusket_backup\plass2_inst\angre_plass2.bat.
- plass2 i spillet (Rancor 22.16): klikk ok, men ingen forhåndsvisning synlig, og krasj etter flere RC_SHIP_VENDOR-forhåndsvisninger. Loggen viser at objektene ble laget 300 enheter (≈ 30 m, 1 enhet ≈ 10 cm) foran ham: for langt unna.
- plass3: start 30 (3 m), steg 5 (avstand) og 2 (høyde), 10–1000. Fjernede objekter slippes først når plassen i en ring på 8 brukes igjen. Høyst 4 nye forhåndsvisninger per sekund. Exe 67c14d10…, 293/293. Angre: RCMusket_backup\plass3_inst\angre_plass3.bat.
- plass3 bekreftet i spillet (Rancor 22.26: «det funker!»).

## Plassering: kategorier og tekst på skjermen (29.12, kat1)
- Tekst på skjermen med spillets egen SetConsoleText: skripthandleren 0x47a170 (registrert 0xc327f1), cdecl, ett argument. Vanlig tekst vises direkte; «translate...» slås opp. Varianter: SetConsoleTextD 0x47a350, SetLowConsoleText 0x478b60, HideCurrentConsoleText.
- Kategorier i skip.ini: [plassering] kategorier=N, [katN] navn/antall/1..n. Numpad * / = neste/forrige kategori (tomme hoppes over). Tekst: «Placement: <kategori> k/n: <klasse>», «Placed: », «Undone: », «Placement mode off».
- .t4 flyttet til 0xf0c400–0xf0e000 (0xf0c400–0xf0d3c2 er gamle reloc-poster; katalog 5 har størrelse 0, så lasteren leser dem ikke). 3719 byte.
- Exe 925ce8bb…, 296/296. Angre: RCMusket_backup\kat1_inst\angre_kat1.bat.
- Neste (Rancor 22.28): bygninger, brygger, butikker, gjerder. Løvverk er ikke viktig.

## Stor plasseringskatalog (29.12, katalog1)
- Kilde: utviklernes redigeringskatalog `Parameters\EditorDef*.txt` (Startup.wd; PotFF-versjonene der de finnes): grupper, MID-klasse per modell (`MID=...`), modellsti relativ til Models (område `[1-9]` utvides), visningsnavn. Lest av `tools/katalog/editordef.py`.
- Utvalg (`tools/katalog/velg.py`): bygninger, brygger (PotFF «molo» = Pier), butikker/boder, gjerder/murer, telt, leirer, verksted, innbo. Ikke trær, stein, huler, fangehull, monstre, NPC-er.
- `tools/katalog/make_katalog.py`: 1747 par-klasser PL_<modell> (kloner av MID-klassen, felt 2 = modellen) i `Parameters\ZZ_Placement.par` i `WDFiles\Mods\ZZ_Placement_1.wd`, og 54 kategorier (2219 poster, ≤ 90 per kategori) med engelske navn (polske navn oversatt). De fire gamle kategoriene er nr. 55–58.
- Exe: katalogpost «KLASSE|Navn», skjermteksten viser navnet. Exe 9f5d937c…, 296/296.
- Ikke sjekket: at alle modellene finnes i Graphics.wd (2 GB, for stor til å hentes), og at MID-kloner lages riktig med 0x59b250.
- Angre: RCMusket_backup\katalog1_inst\angre_katalog1.bat.
- katalog1 i spillet (Rancor 23.22): «det funker», men krasj etter en stund med bytte mellom NPC-er (filloggen: CITIZEN_10 lastet om og om igjen).
- npc1: objekter i ringen slippes bare etter ≥ 10 s (ellers blir de liggende); personer (enheter, vt+0xc & 0x112) lages høyst 1 gang/s og først etter 3 m. Exe a264d569…, 297/297. Angre: RCMusket_backup\npc1_inst\angre_npc1.bat.
- Ønske (Rancor 23.24): butikkeiere skal kunne stå rolig, som i grunnspillet. Ikke kartlagt ennå.

## Faste plasseringer (29.12, fast1)
- skip.ini [fast]: «ID,KLASSE,x,y,z,retning,opphavx,opphavy». Lages én gang per lagring når helten er i sektoren med det opphavet (terrenget lastet), med 0x59b250; heltens egenskap PLF_<ID> hindrer dobbelt. Logg: fiendeskip.bin kode 32.
- Første tre (Rancor 23.29): F1 Pier 2 (3517, 4900, 0), F2 Stand meet big (3698, 4779, 128), F3 Table2 (3712, 4698, 136), alle Map_5_A01 (opphav 0,0).
- Ikke sjekket: at objekter laget slik følger lagringen. Gjør de ikke det, forsvinner de etter lagring og lasting (egenskapen sier «laget»).
- Exe 1746c3a4…, 299/299. Angre: RCMusket_backup\fast1_inst\angre_fast1.bat.
- fast1 i spillet (Rancor 23.36): lastet lagring fra før plasseringen, og alle tre sto der. Lagre og laste på nytt er ikke prøvd ennå.
- fast1 lagring (Rancor 23.39): de tre var der etter lasting av autolagring. Men modusen var på da det ble lagret, og ved lasting ble det laget tilfeldige ting (plassering.bin uendret, så det var forhåndsvisninger, ikke plasseringer).
- last1: ny helt (lasting) -> modusen av, gamle pekere glemmes uten å røres. HUD borte > 3 s med samme helt (meny) -> forhåndsvisningen fjernes og modusen av. Hindrer IKKE at en forhåndsvisning havner i en lagring som tas mens modusen er på. Exe 16c6f469…, 301/301. Angre: RCMusket_backup\last1_inst\angre_last1.bat.
- Ønske: fjerne de tilfeldige tingene i lagringen. Krever et fjerneverktøy (sektorens objektliste ikke kartlagt; 0x59b250 -> 0x591bc0 -> sektor+0x360).

## Kiste med innhold (30.12, kiste1)
- Konsollkommandoen ec.AddObjectToContainer (registrert 0xc4d072, handler 0x7434c0, «%s %d %d») kaller 0x8b6a70(beholder, klasse, antall, 0), stdcall ret 0x10. Beholderen må ha typebitene 0x410412 (CHEST_01, MID_CHEST: felt 0 = 0x410412). Videre: beholder->0x6278b0 -> [beholder+0x178]->0x540f80.
- [fast] 9. felt: «KLASSE:antall;...», lagt i når posten lages. Logg kode 33.
- F4: PL_5_SHIP_03_1 (Old ship «Chest 1», klon av MID_CHEST) på 3542, 4864, retning 132, med 1 Lead Shot (AR_QUIVER_36-AR_BULLETS_01).
- Exe 9a7d9469…, 302/302. Angre: RCMusket_backup\kiste1_inst\angre_kiste1.bat.
- kiste1 i spillet (Rancor 00.15): bare 1 mana potion i kista. Kode 33 viser at 0x8b6a70 ble kalt. ANTATT: tilfeldig innhold (MID_CHEST felt 26 = [1, 60, 30]) overskriver varen.

## Tomme kister (30.12, tom1)
- make_katalog.py: hver beholder (felt 0 & 0x410412) får også en tom variant <KLASSE>_E med felt 26 = tomt, som spillets DROPPED_EQUIPMENT_CHEST. Ny kategori 1 «Empty chests» (32 stk, navn «... (empty)»). Kategoriene er nå 59.
- [fast] F4 byttet til F5 = PL_5_SHIP_03_1_E (tom) med 1 Lead Shot. Exe uendret (kiste1).
- Angre: RCMusket_backup\tom1_inst\angre_tom1.bat.
- tom1 i spillet (Rancor 00.26): paint pigment og en sopp, ingen Lead Shot. Logg: F5 laget (kode 32) og 0x8b6a70 kalt (kode 33).
- Årsak 1 (BEVIST statisk): feil argumentrekkefølge. 0x8b6a70(beholder, klasse, plass, antall): «%s %d %d» = klasse, plass, antall. 0x8b6a70 -> 0x6278b0(desc, plass, antall) -> 0x540f80(desc, plass, antall, 0, 0), antall i [esp+0xf4] må være > 0. Vi sendte antall 0 som 4. argument, så ingenting ble lagt i. Spillet selv kaller med plass -1 (0x64d7dd).
- Årsak 2 (ANTATT): tilfeldig innhold styres av mer enn felt 26. Tomme kister får nå felt 6 = 0 (ikke MARKER_CHEST), 26 = tomt, 27 = 20, 30 = 0, som DROPPED_EQUIPMENT_CHEST.
- tom2: exe 82699dfa…, 302/302; ZZ_Placement_1.wd ny; [fast] F5 -> F6. Angre: RCMusket_backup\tom2_inst\angre_tom2.bat.
- tom2 i spillet (Rancor 00.32, skjermbilde): kisten viser «Lead Shot» som navn og kan ikke åpnes. Lead Shot kom altså i (feil 1 løst), og ikke noe tilfeldig. Men felt 6 = 0 og/eller 27 = 20 gjorde den til en beholder av typen «sluppet gjenstand».
- tom3 (klar, venter på at spillet lukkes, wd-en er låst): tomme kister beholder felt 6 (MARKER_CHEST) og 27 (0x20008), felt 26 tomt og 30 = 0. [fast] F6 -> F7. Angre: RCMusket_backup\tom3_inst\angre_tom3.bat.
- tom3 installert 30.12 00.35.
- tom3 i spillet (Rancor 00.42): kisten åpnes, og bare Lead Shot ligger i den. Tomme kister virker (felt 26 tomt, 30 = 0, resten som MID_CHEST).
- Krasj: forhåndsvist RC_SHIP_VENDOR ble drept av en plassering (fysikk), gikk i vannet (filloggen: SWIMMING), krasj da det ble byttet til kategori Empty chests.
- ec.RemoveObject (handler 0x73ea20) = 0x8ae730(obj): [obj+8] & 2, så obj->vt+0x90(0,0). Konsollkommandoene gjelder 0x4f16d0() = [0xddbf34] eller markørens mål [0xddbf90].
- npc2: forhåndsvisninger fjernes med 0x8ae730; en forhåndsvisning som er borte av seg selv glemmes uten å røres. Exe 2d9b24a7…, 302/302. Angre: RCMusket_backup\npc2_inst\angre_npc2.bat.

## Statiske stedfortredere i forhåndsvisningen (30.12, pv1)
- Ønske (Rancor 00.48): personer og fysikk-props skal være statiske til man trykker 5.
- make_katalog.py: for personer (nf 53 og RC_SHIP_VENDOR) og fysikk-props (PHX_*, MID_PHX*, felt 0 = 0x10412) lages en stedfortreder PV_n = klon av MID_S_NOCLIP (ingen kollisjon). Fysikk-props: samme modell (.vdf). Personer: borgens rustningsstativ (I4\ADDONS_06\4_ADDONS_06_1.vdf). Animerte modeller (.chv) får ingen stedfortreder. 74 PV-klasser, 87 poster.
- Post «KLASSE|Navn|PV_n». Exe: forhåndsvisningen bruker PV_n; numpad 5 lager den ekte klassen på samme sted og med samme retning, og fjerner stedfortrederen. De fire gamle kategoriene lages nå også av generatoren.
- Exe 1436289f…, 303/303. Angre: RCMusket_backup\pv1_inst\angre_pv1.bat.

## Handlere: spillets butikktyper og våpenhandler (30.12, gun1)
- Problem (Rancor 01.00): plasserte butikkeiere kan ikke samhandles med (ingen butikk, ingen samtale).
- Exe: vend2(o) leser skip.ini [butikker]/[butikkN] (klasse, type, antall, varer KLASSE:antall) og setter opp butikk som c_vend (0x8af360, 0x8b5bf0, 0x53f940, 0x8af530, 0x8b26e0). Kalles for alt som lages (Create, plassering, [fast]). c_tale åpner for alle enheter med butikk (+0x198) uten spillets eget samtaleobjekt (+0x3f4); valgt mål sjekkes før space-trykket.
- Butikktyper (navn ut fra pristypene i SP_-postene; ANTATT ut fra innholdet): 0 Blacksmith, 6 Mage shop, 9 Bowyer, 11 General trader, 12 Thief, 14 Tailor, 19 Music shop. SHOPKEEPER_01–07 får disse. Varer: de to første klassene per pristype (felt 6 for nf 77/51/50, felt 27 for nf 52). Alkymist (type 4) mangler: pristypene 33–36/43/54 er ikke kartlagt.
- Våpenhandler: RC_GUN_DEALER (klon av NPC_TRADER_01, RC-sjømannen), butikktype 51 = SP_RC_GUN_01–03 (pristype 0, 93, 94) i ZZ_Placement_1.wd. Skytevåpen har nå pristype 93 og kuler 94 (felt 6) i ZZ_RCMusket.par (twx/recipes/par.py og installert wd). Varer: 4 musketter, 2 flintlåser, 4 duellpistoler, Lead Shot x20.
- Exe 4d15b987…, 307/307. Angre: RCMusket_backup\gun1_inst\angre_gun1.bat.

## Fjerneverktøy (30.12, fjern1)
- Numpad - i plasseringsmodus fjerner valgt objekt med spillets egne deler av ec.RemoveObject: 0x4f16d0() ([0xddbf34] eller markørens mål [0xddbf90]) og 0x8ae730(objekt). Aldri helten, ditt skip eller forhåndsvisningen. Logg i plassering.bin type 3 med posisjon.
- Bare ting spillet lar deg sikte på (personer, kister, gjenstander, trolig fysikk-props). Statiske bygninger og murer kan ikke siktes på; det krever sektorens objektliste (ikke kartlagt).
- Exe 29928d14…, 308/308. Angre: RCMusket_backup\fjern1_inst\angre_fjern1.bat.

## Bakeverktøy (30.12, bake1)
- ExpandedWorld_BakeIn.exe i spillmappa (tools/bake/bake_in.c, bygget med i686-w64-mingw32-gcc -static). Leser RCMusket\plassering.bin, tar bort angrede (type 2) og fjernede (type 3) plasseringer (samme objektpeker) og det som allerede står i [fast] (samme klasse innen 2 enheter), viser lista med visningsnavn og spør (Enter = alle, numre = hopp over, Q = avbryt). Legger til [fast]-linjer «B<ååmmddttmm><nr>,KLASSE,x,y,høyde,retning,opphavx,opphavy», kopierer skip.ini og flytter plassering.bin til RCMusket_backup\bakt\. Sletter ingenting.
- Exe: [fast] z er nå høyde over bakken (0 = bakken; ellers terrenghøyde + z), som 9/3 i plasseringsmodusen. Exe d88c3382…, 308/308.
- Testet på kopi av skip.ini og plassering.bin (14 poster: 2 angret/flyttet, 3 allerede i [fast], 9 foreslått).
- Angre: RCMusket_backup\bake1_inst\angre_bake1.bat.

## fjern2 (30.12): diagnose for fjerneverktøyet
- Rancor: fjerning av skipsbyggeren (RC_SHIP_VENDOR) virket ikke; plassering.bin fikk ingen ny post (type 3) i dag.
- Ny kodedel .t5 (0xf08400-0xf0c400, død reloc-tabell) fordi .text/.t2/.t3/.t4 er nesten fulle.
- Numpad - i plasseringsmodus: logger alltid type 4 (forsøk, objektet 0x4f16d0() ga) i plassering.bin og skriver RCMusket\objdump.bin:
  hode (helt, sektor, s+0x70, [0xdd4ad4], nivå 0 og dets +0x70, [0xddbf34], [0xddbf90], mål, siktepunkt, sektoropphav/størrelse, båt, forhåndsvisning),
  0x400 byte av sektor, rutenett, mål og [0xddbf34], og objektene i rutenettet (bredde +0x1f0, ruter +0x1f8 à 20 byte, liste +4, neste obj+0xe8,
  rute 160): de 20 første + alle innen 40 m av siktepunktet, høyst 400. Bare lesing, IsBadReadPtr på hver peker. Fjerningen ellers som før.
- Funnet statisk: ec.CountUnitsInArea (0x74d710) -> 0x8f9230(nivå, x, y, r, liste) -> [nivå+0x70]->0x58aea0 (kulesøk i rutenettet).
- 0x4f16d0: [0xddbf34] brukes hvis flagg 4 og fiendesjekk (0x4f11c0); ellers [0xddbf90] hvis [0xddbf34] er 0 eller [0xddbf90] har flagg 4.
- Test: 310/310 PASS, sha cb97ec5c…. Installert; backup og angre_fjern2.bat i RCMusket_backup\fjern2_inst.
- Plan etter loggen: fjernemodus med markør (forhåndsvisningen som sikte), nærmeste objekt med navn på skjermen, Numpad - fjerner.

## fjern3 (30.12): fjernemodus med sikte
- fjern2-loggen: skipsbyggeren ble fjernet når interaksjonsikonet var oppe ([0xddbf90]); brygga (Pier 2) ga aldri mål. Rutenettet på sektor+0x1f0
  (det ec.CountUnitsInArea bruker) har bare enheter (75 i sektoren, vt 0xc9106c/0xc9632c). [0xdd4ad4] = gjeldende sektor.
- Hovedrutenettet (0x57cc10, via 0x6240c0 flytt / vt+0xc0 velger liste): bredde +0x1d0, høyde +0x1d4 (32x32), ruter +0x1d8 à 20 byte, 160 enheter.
  Liste 0 statiske (vt 0xca4224 MID-props, vt+0xc0=0): start rute+8, neste obj+0x1c. Liste 1 løse (enheter, kister 0xc95b24, boder 0xc98484): start +4, neste +0x18.
  Klassetabell: [0xd71100] + id*0x13 (0x425790); navn->id via hash 0xd71110 (0x4cb690).
- Numpad - i plasseringsmodus = fjernemodus: forhåndsvisningen bort, siktepunktet (avstand 8/2) velger nærmeste objekt (flagg [o+8]&2) innen 6 m i 3x3 ruter;
  tekst «Remove: object|person <id> (x.x m) | numpad - = remove, 5 = back». Numpad - igjen fjerner (0x8ae730; egne plasseringer via ringen), logg type 3.
  Numpad 5 = tilbake. Aldri helten, skipet, forhåndsvisningen. Koden i .t5 (odump-diagnosen fjernet). Tilstand FJ[6] i .t5w.
- Test 314/314 PASS, sha 8d2bb4a1…. Installert; backup og angre_fjern3.bat i RCMusket_backup\fjern3_inst.
- Ukjent: om fjerning av objekter som er bakt inn i kartet blir lagret i save.

## bake2 (30.12): fjerninger bakes inn
- Rancor: fjerning blir husket av lagringen (også for ting fra kartet). Bakeverktøyet skal ta med fjerninger.
- Exe: klassenavn fra id via navnetabellen 0xd71110 (bøtter +4, antall +8; node neste +0, navn char* +8, id +0xc) vises i fjernemodus og logges i
  type 3-posten (før: «(removed)»). Ny [fjern] i skip.ini: «ID,KLASSE|#id,x,y,opphavx,opphavy»; plfjern (i .t5) kalles fra plfast ved ny sektor,
  fjerner objektet med den klassen innen 3 enheter (hovedrutenettet), heltens PLR_<ID> = 1. Logg 35.
- BakeIn (bake2): type 3 kjennes igjen på posisjon (3 enheter, samme opphav) + klasse (navn, ellers id ob[3]): avlyser plassering i lista og/eller
  tar posten ut av [fast]; ellers ny [fjern]-post. Lista viser «Legges til», «Tas ut av [fast]», «Fjernes fra kartet»; numre kan hoppes over.
  Prøvd på kopi av ekte filer: 9 nye (hopp over 1,2,3,6 = gamle Shipwright-tester + manakista), F2 ut av [fast], 10 ting fra kartet (#id).
  Andre kjøring dobler ingenting.
- NB: #id-poster avhenger av klasse-id-ene; endres par-filene (nye klasser foran), kan id-ene flytte seg. Nye fjerninger logges med navn.
- Test 317/317 PASS, sha edadbe7e…. Installert exe + BakeIn; backup og angre_bake2.bat i RCMusket_backup\bake2_inst.

## sett1 (30.12): piratbrygge («Smuglervika») ved Pier 2
- Pil opp ytterst på Pier 2: 3518,4932, z -157,1 (dekket), retning +y. Pier 2 (DLC_6_HOUSE_05_2, retning 0) går langs +y, midtpunkt 4900, ca. 7 m lang.
- Exe: [fast] z kan være «@X;Y;tillegg» = terrenghøyden i X,Y + tillegg (absolutt), fjzref i .t5. Bryggedeler i vannet: @3517;4900;0 (samme som F1).
- skip.ini [fast] D01-D28: 3 bryggedeler (4962, 5024, T-ende 5070 retning 64), PHX-tønner/kasser sluppet på dekket (@...;35),
  båt, kasser, piratbål, spillbord, skjelett, fyrlykt (3610,4760), 2 boder (5_STAND_01) med RC_GUN_DEALER og SHOPKEEPER_01, telt, vogn, utstyr, palisade.
  Førsteutkast: posisjoner ut fra kjente punkter på stranda; finjusteres etter skjermbilder.
- Test 318/318 PASS, sha 5ce40e77…. Installert exe + skip.ini; backup og angre_sett1.bat i RCMusket_backup\sett1_inst.
- 30.12 20.57: Rancor angret sett1 (angre_sett1.bat kjørt, bekreftet: exe = bake2, skip.ini = før sett1). Resultatet var uakseptabelt: ting stablet
  oppå hverandre. Lærdom: ingen blind masseplassering uten målte modellstørrelser; set-dressing gjøres av Rancor i plasseringsmodus, eller én og én ting
  med kalibrering. fjzref (@X;Y;tillegg) beholdes i koden, men er ikke installert.

## work1 (30.12): statiske handlere – diagnose
- ec.SetIsScriptCommandTarget 1 (flagg 0x8000000 i [enhet+8], 0x517920) og ec.SuspendUnit (0x8aea20 -> 0x512270) holdt ikke NPC-en på plass (Rancor testet).
- Spillets måte: arbeidssystemet (Parameters\work_config.xml, 22 grupper, 150 arbeid). Handlere står ved usynlige arbeidspunkter
  («Selling», MESH NODE_SELL.vdf, WORK_TIME 3-21, RADIUS 3, SHOP_TYPE). Parser 0x55d5c0 (arbeid+0x20 = node-modellnavn). Ingen par-klasse for noder;
  kampanjekartene (.lnd) er ikke lesbare her. AttachCustomWork (0x7411e0 -> 0x524760) gjelder verktøy i hendene, ikke plassering.
- Diagnose: i fjernemodus skriver Numpad / RCMusket\workdump.bin (objekter innen 8 m: 0x400 byte + navn; nærmeste enhet 0x1400 byte + 0x200 byte av
  hvert objekt den peker på). Test 318/318, sha 0a7eee4c…. Backup og angre_work1.bat i RCMusket_backup\work1_inst. Numpad / byttet til Numpad + (/ bytter kategori); i tillegg dumpes en person automatisk rett før den fjernes. Installert, sha 2e991876….
- 22.26: Rancor: fjernemodus viser aldri navn (bare «object id»). Dumpen tar nå alt som fjernes + navnetabellens hode, 12 noder og nøkler (tag 5/6/7). sha 1e4088ad…

## stay1 (30.12): ordre-eksperiment for stående NPC-er
- workdump: fast handler (id 2246, 2687,2542) og vandrende Shipwright (20157). Ingen arbeidspunkt-objekt i rutenettet. RTTI virker
  (vtabell-4 -> COL -> TypeDescriptor): enhet CUnit 0xc9106c, hjerne [enhet+0x3f4] = AI::MobBrain 0xc99eec. NpcBrain-oppførsler finnes:
  NpcStayBehaviour (vt 0xcb4564), WanderBehaviour, PrivateWorkBehaviour, WalkOnGraphBehaviour, NodeWalkerSuspend.
- Kartets ordre til enheter: 0x58d650 -> ordre (type 0 gå til 0x28 byte, 1 følg, 2 posisjon/retning via 0x56ccd0, 3 {3,3,verdi}) ->
  0x8fb800(hjerne, ordre) (thiscall, legger i [hjerne+0x1c0]). Allokator 0xa59e50(størrelse, 0x264, 0xc7e7b0).
- Eksperiment i fjernemodus mot vist person: Numpad 7 = type 2 (her, modus 3), Numpad 9 = type 3, Numpad 1 = type 0 (gå hit). 318/318, sha e394c06b….
  Installert. Angre: RCMusket_backup\work1_inst\angre_work1.bat (gir bake2-exe).
- stay2 (22.50): «takes no orders» for alle: MobBrain +0x64 = 0x620004 (ingen 8) også hos den faste handleren -> ordre er ikke forklaringen.
  Hjerne-forskjell fast/vandrende: +0x3c 0/100, +0xb0 1/0, +0x88 0/2, +0x94 0/1. Eksperiment: Numpad 7 = +0x3c=0, Numpad 9 = +0xb0=1,
  Numpad 1 = begge + stopp. Tekst viser verdiene før. 318/318, sha 2dbf3be2…. Installert.
- 22.52: stay2 virket ikke. Rancor: satt på vent. Oppsummering i docs/statiske_npc.md.

## plass1 (30.12): ting havnet oppå forhåndsvisningen
- Årsak: ny forhåndsvisning (og ekte ting etter stedfortreder) ble laget i samme runde som den gamle ble fjernet (0x8ae730); kollisjonen til den
  gamle var der fortsatt, så den nye landet oppå (z 0 = bakken inkl. objekter).
- Fiks: når forhåndsvisningen må byttes, fjernes den gamle og den nye lages runden etter (pvt bakdatert, så ingen ekstra ventetid).
  Stedfortreder -> ekte: stedfortrederen fjernes, den ekte lages runden etter (plvent i .t5, PVK/PVF/PVI i .t5w; nullstilles ved lasting).
- Testmiljøet kjører to runder per tastetrykk. 318/318, sha 13c81bcf…. Installert. Angre: RCMusket_backup\work1_inst\angre_work1.bat (bake2-exe).

## kat2 (30.12): kategorier for lys, fysikk og feller
- make_katalog.py: «Lights and fire» (54: partikler under MID=MID_FIRE/MID_TORCH i EditorDef*, PL_-kloner med felt 2 = .prt, uten test/røyk/tåke/
  teleport; + PHX_UG_LAMP), «Physics objects» (47: alle PHX_ uten _TUT/_FX/skred/svømme), «Traps» (31: TRAP_01-10, TRAP_HOLD_01-10,
  TRAP_BOMB_01-10, TRAP_SPELL; spillets egne, type 0x90412 – uprøvd om de blir aktive feller). De tre gamle fysikk-kategoriene er slått sammen.
- 59 kategorier, 2394 poster. Installert ZZ_Placement_1.wd + skip.ini (katalogseksjonene byttet, [fast]/[fjern]/[shipwright] beholdt);
  backup og angre_kat2.bat i RCMusket_backup\kat2_inst.

## fiender1 (30.12): fiender i plasseringsmodus med nivå
- Navn fra språkfilene (lan: [len][nøkkel][len][utf16]): Necris = SKELETON_*, Scapulari = SEAGUY_*; ingen piratfiender i spillet.
- Nivå i felt 25; 26 = 15·L²+140 (HP), 27 = 26//30, 28 = 270+30·L (stemmer for spillets egne nivåer). make_katalog.py: 12 fiender × 17 nivåer
  (1,3,5,8,10,13,15,18,20,25,30,35,40,45,50,55,60) = EN_X_Lnn. Pirater = BANDIT_01_V / BANDIT_BOW med MOD\RC\MANN_[1-6].chv. Kategorier
  «Enemies: Pirates/Necris/Scapulari»; post «EN_X|Navn|PV|L».
- Exe: pvklasse stopper ved 4. felt; fiende(k) leser L; Numpad 9/3 = nivå (ENI i .t5w, start 10) med tekst «Navn: level N»; Numpad 5 lager EN_X_Lnn.
  Test 319/319, sha f26e2b3f….
- FEIL i kat2 rettet: sammenslåingen hadde fjernet [plassering] (kategorier=) fra skip.ini. Nå beholdes seksjonen, kategorier=62.
- Installert exe + ZZ_Placement_1.wd + skip.ini; backup og angre_fiender1.bat i RCMusket_backup\fiender1_inst.
- sabel1 (23.20, Rancor «fiendetype, pirat med sabel»): EN_PIRATE_SABER = BANDIT_01_V med RC-sjømannen, felt 18 (høyre hånd) = WP_SABER_15/25/35/45/50
  etter nivå (≤15/≤25/≤35/≤45/resten), felt 20 (skjold) = ingen. Bare katalog + skip.ini (exe uendret); merge beholder nå [plassering].
  Backup og angre_sabel1.bat i RCMusket_backup\sabel1_inst.

## lenke1 (eksperiment, statiske vendors)
- Erstatter stay2 (hjernepirking, virket ikke). I fjernemodus mot en person: Numpad 7 = lenk/slipp, Numpad 1 = slipp alle.
- En lenket person settes tilbake til hjemmepunktet hver runde: posisjon +0x58/+0x5c/+0x60, så spillets egen vt+0xb4 (0x6240c0) som oppdaterer rutenettet.
- Maks 8, glemmes ved lasting. Ikke lagret i save ennå (bare eksperiment).
- exe sha 5320233a…, 319/319 PASS. Angre: RCMusket_backup\lenke1_inst\angre_lenke1.bat

## lenke2 (retting av lenke1-krasj)
- lenke1 krasjet ved Numpad 7: vt+0xb4 (0x6240c0) er `ret 4` og tar en peker til ny 4x4-matrise (kopieres til +0x28..+0x67). Den ble kalt uten argument -> ødelagt stakk.
- Nå lagres hele matrisen (posisjon + retning) ved lenking, og den sendes med. Feltene skrives ikke direkte lenger (funksjonen trenger gammel posisjon for rutenettet).
- exe sha 88faaa19…, 319/319 PASS. Angre: RCMusket_backup\lenke2_inst\angre_lenke2.bat

## lenke3 (gangrute tømmes)
- lenke2 testet: personen ble holdt på plass, men gåanimasjonen fortsatte.
- SuspendUnit (0x8aea20 -> 0x512270) tømmer gangruten via hjerne vt+0x20(1) -> [[hjerne+0x78]+0x10] -> 0x8d64f0, men fjerner også enheten fra sektoren (0x58f3a0), så den brukes ikke direkte.
- lenke3 kaller 0x8d64f0 på ruten hver runde for lenkede personer (med pekersjekker). exe sha 73ecea21…, 319/319 PASS.
- Angre: RCMusket_backup\lenke3_inst\angre_lenke3.bat (gir lenke2).

## plass4 (personer/fiender i lufta, muskettpirater i katalogen) — installert sammen med lenke3
- Personer/fiender med stedfortreder landet oppå stedfortrederens kollisjon: den ekte ble laget én runde etter. Nå venter plvent 0,4 s, og ingen ny forhåndsvisning lages mens en ekte venter. Ny test: 0,2 s etter numpad 5 er ingenting laget.
- Enemies: Pirates har nå RC_PIRAT_MUSKETT_01 (nivå 8) og _02 (nivå 40), faste nivåer fordi exe-en kjenner dem på klassenavnet. Bare skip.ini endret (wd-innholdet likt).
- Navnene plass2/plass3 var brukt før (RCMusket_backup); denne runden heter plass4. En ekstra fil skip_for_plass2.ini havnet i gamle plass2_inst (harmløs).
- exe sha d236b2a9…, 320/320 PASS. Angre: RCMusket_backup\plass4_inst\angre_plass4.bat (gir lenke2-exe og forrige skip.ini).

## musk1 (muskettpirat med nivå, som archer) — installert
- Rancor 00.32: «poenget med han var at han skulle ha samme logikk som archer». Katalogen lager EN_PIRATE_MUSKET_L01–L60 fra BANDIT_05_V med muskettfeltene fra tools/pirat/make_pirat.py (18 WP_RC_PIRATMUSKETT, 21 AR_QUIVER_36-AR_BULLETS_01, 45 HUMAN_RC_MUSKET.act, modell MANN_[1-6]) og nivåformelen (25/26/27/28) som archer. Vanlig nivåskade; exe-ens prosentregel gjelder fortsatt bare RC_PIRAT_MUSKETT_01/02.
- De to faste muskettpostene fra plass4 er tatt ut av Enemies: Pirates (Create-klassene finnes fortsatt).
- Risiko: katalogen viser til WP_RC_PIRATMUSKETT og HUMAN_RC_MUSKET.act i ZZ_RCPirat_1.wd, som kommer etter ZZ_Placement_1.wd alfabetisk. Ukjent om spillet løser slike navn etter at alle mods er lest.
- Angre: RCMusket_backup\musk1_inst\angre_musk1.bat

## gud1 (udødelig og sprintfart i plasseringsmodus) — installert
- Udødelig: spillets Immortal-kommando (0x744260) kaller [0xdd4b6c]->0x62d200(1/0); tilstand [[h+0x10a0]] (2 = på). Slås på med modusen og av igjen når modusen slås av, bare hvis vi slo den på. Ikke testbar i emulatoren.
- Fart: hero.move.fastrunspeed (0xd7f360, 1,0) og fastswimspeed (0xd7f364, 1,3) ganges med x1,0/1,5/2/3/4/6 (Home opp, End ned). Gjelder bare når helten sprinter (0x635154). Tilbake når modusen slås av. Ny test PASS.
- exe sha a77ce9fd…, 321/321 PASS. Angre: RCMusket_backup\gud1_inst\angre_gud1.bat (gir plass4-exe).

## laste1 (lasteskjermbilde, test) — installert
- Spillets bilder ligger i Graphics.wd (2 GB, kan ikke hentes). Eneste funne navn: Textures\Interface\Bkg\BkgSlideShow<0..49>.<bmp|tga|jpg|dds> (0x4a1d40; numre som mangler hoppes over; vises via CSlideShowDialog 0x15 når interface.ShowSlideShow=1, 0x4a68b0). Usikkert om det er lasteskjermen.
- ZZ_EWLoading_1.wd (ny fil i Mods) har alle 50 numre med Rancors bilde, 1280x720 DXT1 med headeren til BkgMainMenu.dds. Bygges av tools/loading/make_laste.py.
- Angre: RCMusket_backup\laste1_inst\angre_laste1.bat (flytter wd-en ut).

## musk2 (muskettpirat: våpen og fiendskap) — installert
- musk1 testet: muskettpiraten hadde ikke våpen, og de andre piratene angrep ham. Laste1 testet: lasteskjermen er ikke BkgSlideShow.
- Årsak 1: katalogen (ZZ_Placement_1.wd) viste til WP_RC_PIRATMUSKETT / AR_QUIVER_36-AR_BULLETS_01, som ligger i filer som lastes etter den. EN_PIRATE_MUSKET_L* ligger nå i ZZ_RCPirat_2.wd (egen par, guid PLMUSKT), som kommer etter ZZ_RCMusket.wd og ZZ_RCPirat_1.wd.
- Årsak 2: felt 23 (part) var 20 (bandittene) mens katalogpiratene har 25. Satt til 25.
- skip.ini uendret. Angre: RCMusket_backup\musk2_inst\angre_musk2.bat

## musk3 (muskettpiratens våpen) — installert
- musk2 testet: fortsatt uten våpen, oppfører seg som en landsbyboer. filelog.txt viser at par-filene ikke leses alfabetisk: ZZ_RCMusket.par først, så ZZ_PlacementMusket.par, ... ZZ_Placement.par, ... ZZ_RCPirat.par. WP_RC_PIRATMUSKETT fantes derfor ikke da muskettpiratene ble lest.
- Lærdom: en par kan bare vise til klasser i par-filer som leses før den (sjekk rekkefølgen i RCMusket\filelog.txt).
- Musketten er kopiert inn i ZZ_PlacementMusket.par som WP_EN_PIRATMUSKETT (fra installert ZZ_RCPirat_1.wd, tools/katalog/kilder/). Den viser til SNDSET_WP_MUSKET (ZZ_RCMusket.par) og spillets egne klasser. Navn i Language\GAME_DATA_EWPIRAT.lan.
- Bare ZZ_RCPirat_2.wd endret. Angre: RCMusket_backup\musk3_inst\angre_musk3.bat

## musk4 (muskettpirat og bueskytterpirat som ekte banditter) — installert
- musk3 testet: muskett OK, men han gikk rundt og ropte HELP når han ble angrepet (sivil).
- BANDIT_BOW er sivil: felt 1 = CITIZEN_13, part 23 = 25 (som CITIZEN_13 og SHOPKEEPER_01). Banditter: felt 1 = BANDIT, part 20 (BANDIT_01_V, BANDIT_05_V). Necris 21, Scapulari 19.
- Pirate archer bygger nå på BANDIT_05_V (spillets bueskytende banditt, WP_BOW_04). Pirate (musket) beholder felt 1 BANDIT og part 20 fra BANDIT_05_V (musk2 satte 1 = None og 23 = 25).
- skip.ini uendret. Angre: RCMusket_backup\musk4_inst\angre_musk4.bat

## mann2 (flere piratmodeller) — installert
- Rancor 01.07: «trenger ikke voldsom variasjon, men mer enn nå». MANN_7–12 laget av delene som allerede finnes i mannrc (hoder 2/3/4/6, hatt 1/2/3, hår 16/23 og DLC_HAIR_03_01, kropper NPC_01_1/01_3/02/05/14/16, NPC_05_C3). Hår bruker HAIR_01_C18 (TW2s egen) så spillets egne hårteksturer ikke overstyres.
- ZZ_RCSkonnert_6.wd = den installerte (beholder ANI_KANONREKYL.chm og KANON.chv) + nye filer (tools/rc_ship/mannskap/legg_til_menn.py). MANN_1–6 uendret.
- Katalogpiratene, muskettpiratene og RC_GUN_DEALER bruker MOD\RC\MANN_[1-12].chv (spillet bruker selv tosifrede områder, f.eks. COW_01_c[1-12].dds). Mannskap, skipshandler og de gamle Create-piratene har fortsatt [1-6].
- Angre: RCMusket_backup\mann2_inst\angre_mann2.bat

## flint1 + vill1 (flintlåspirat og pirat-villagers) — installert
- Rancor 01.15: villagers som går rundt, ikke fiender, pirater, angriper hvis de blir angrepet; flintlås-fiendepirat med spillerens flintlåsanimasjon, nivå som archer/musket.
- vill1: kategori «People: Pirates», VP_PIRATE_L01–L60 fra GUARDIAN_10 (part 25 som borgerne, men TM_GUARDIAN.smt + HUMAN_GUARD.act og våpen; CITIZEN_13 har ingen og flykter), sabel etter nivå som sabelpiraten, MANN_[1-12]. Vaktoppførsel: kan trolig også blande seg når helten angriper andre borgere.
- flint1: EN_PIRATE_FLINTLOCK_L01–L60 i ZZ_RCPirat_2.wd (BANDIT_05_V, part 20). Våpen WP_EN_PIRATPISTOL = kopi av WP_BOW_01-WP_PISTOL_01 (ZZ_RCMusket.par, leses først; MOD_PISTOL_01.chv) med 56/57 = 100, 29 = 8 og lyd SNDSET_WP_FLINTLOCK. ActionSets\HUMAN_RC_PISTOL.act (tools/katalog/pistolact.py): muskettpiratens sett der hvile/sikte/blokk = PISTOL_IDLE (150), skudd = PISTOL_SHOOT_RELOAD_1 (37, brytbar 25–37), gange = PISTOL_WALK (32, fart og FRAMES fra STATE_MOD_PistolWalkFwd); løp (N_MUSKET_RUN) og sidesteg (FIGHT7) beholdt.
- Kategorier 62 -> 63 (People: Pirates er kat60). Angre: RCMusket_backup\flint1_inst\angre_flint1.bat

## flint2 (omlading som nedkjøling) — installert
- Rancor 01.29: «RC sin flintlock lade animasjon ... som en cooldown». Flintlåspiratens ladetrinn (Tighten) spiller nå RCs PISTOL_RELOAD_1.chm (105 bilder ≈ 3,5 s, brytbar 95–105) før han sikter igjen. Filen ligger i ZZ_RCPirat_2.wd (Models\MOD\MOCAP\PISTOL_RELOAD_1.chm, kilde tools/katalog/kilder/).
- Angre: RCMusket_backup\flint2_inst\angre_flint2.bat

## bombe1 (bombepirat, forarbeid)
- RC har en egen bombekaster: HUMAN_BOMB.act med Strike5 Tighten/Tightened/Shoot = ENEMY_BOMB_1(.chm/_TIGHTENED), våpen GRENADE_01 (EQ\WEAPONS\GRENADE_01\WP_GRENADE_01_1/2.vdf), missil MIS_THROW_GRENADE_01, eksplosjon EXPL_GRENADE (WEAPONS\expl_grenade.prt), TEST_ENEMY_BOMB. Samme bue-mekanikk som TW2s bueskyttere.
- RCs graphics.wd er 5,5 GB; uttrekk via hent_bombe_rc.bat/.ps1 + bombe_indeks.tsv i TW2-mappa (tools/bombe/), skriver til RCMusket_staging\bombe_rc. Leser bare.
- Funnet samtidig: RCMusket_staging\skonnert_2a\toc\Graphics.wd.toc.bin = innholdslista til TW2s Graphics.wd (kan brukes til å finne lasteskjermbildet).

## bombe2 (bombepirat) — installert
- RC-filene hentet med hent_bombe_rc.bat (15 filer, sha OK) -> tools/bombe/kilder/.
- EN_PIRATE_BOMBER_L01–L60 (BANDIT_05_V, part 20, nivå som archer) i ZZ_RCPirat_2.wd. Kategori Enemies: Pirates post 6.
- Våpen WP_EN_BOMBE: kopi av piratpistolen med usynlig modell (MOD_PISTOL_01.chv med alle punkter i origo = tools/bombe/kilder/TOM_VAAPEN.chv) og SNDSET_WP_BOW.
- Ammo AR_EN_BOMBER (kopi av AR_QUIVER_36-AR_BULLETS_01) -> MIS_EN_BOMBE: MIS_STONE (bue, 600) med RCs granatmodell EQ\WEAPONS\GRENADE_01\WP_GRENADE_01_1.vdf og eksplosjon som bombefella MIS_TRAP_BOMB_01 (20 = 40, 28 = 50, 10/11 = 75/55, 34 = EXP_TRAP_BOMB_01 = TW2s TT\EXPL\EXP_BOMB_01.prt). RCs egen expl_grenade.prt er ikke brukt.
- ActionSets\HUMAN_RC_BOMBE.act (tools/katalog/bombeact.py): hvile/blokk = THROW_IDLE, lade = ENEMY_BOMB_1 0–18 (granaten i høyre hånd ved 3–5), sikte = ENEMY_BOMB_1_TIGHTENED, kaste = ENEMY_BOMB_1 44–95 (TW2 slipper prosjektilet når Shoot starter; RC slipper ved 51). Gange/løp arves fra HUMAN.act.
- Angre: RCMusket_backup\bombe2_inst\angre_bombe2.bat

## bombe3 (bomben sprengte ved spawn + forsinket kast) — installert
- bombe2 testet: bombepiraten virket, men sprengte med en gang han ble laget; stor forsinkelse mellom kast og bombe; flintlåskuler og bomber «forstyrrer kamera heftig» (ikke forklart ennå).
- Missilet bygger nå på PotFF-entens kastede stein MIS_ENT_02 (verdier kopiert; PotFF-par leses etter vår par, så lyd = SNDSET_MIS_STONE og treff = EXP_TRAP_BOMB_01). Felt 20 (bombefellenes 40-100, trolig utløsningsradius) er borte.
- Prosjektilet slippes ved slutten av Shoot (brytbar-punktet), ikke ved starten: kast = ENEMY_BOMB_1 28-55, brytbar 51-55 (RCs slipp = 51).
- Angre: RCMusket_backup\bombe3_inst\angre_bombe3.bat (gir bombe2).

## rek1 (kamerahopp ved treff fra fiendeskudd) — installert
- Rancor 01.47-01.49: kameraet hopper når han blir truffet av kuler/bomber, ikke av sabelpirater.
- Årsak (sannsynlig): fiendevåpnene var kopier av spillerens våpen og arvet felt 65 = exe-ens merke (struct +0x94..0x97): rekylbyte +0x97 (musket 10, pistol 12) gir kamerarekyl via 0x468f20 (patch_recoil.py / patch_flintlock.py kjenner våpnene på denne byten), og pistolen/bomben hadde bit 8 «skyt med en gang» (hopper over lading/sikting).
- Felt 65 = 0 på WP_EN_PIRATMUSKETT, WP_EN_PIRATPISTOL og WP_EN_BOMBE: vanlige buer for exe-en. Bomben: Shoot = ENEMY_BOMB_1 48-95 igjen (slipp ved start av Shoot i vanlig bue-modus); forsinkelsen i bombe2 skyldtes trolig «skyt med en gang»-modusen.
- Ikke endret: Create-piratene RC_PIRAT_MUSKETT_01/02 bruker WP_RC_PIRATMUSKETT (ZZ_RCPirat_1.wd) med rekylbyte 10.
- Angre: RCMusket_backup\rek1_inst\angre_rek1.bat (gir bombe3).

## potff2 (PotFF inn i én verden) — installert
- Se docs/potff_inn.md. Ny fil WDFiles\Mods\ZZ_EWWorld_1.wd (kampanjeoppsett + EW_WORLD-quester). Angre: RCMusket_backup\potff2_inst\angre_potff2.bat (flytter wd-en ut).
- Testøya (Dead Man's Treasure) er ikke med (Rancor 11.54: skal senere til en annen plass).

## potff3 — installert
- Dialogfila: PotFFs gestetabell flyttes nå med hovedspillets 783 dialoger (tools/potff/dlgfmt.py). Ellers likt potff2. Angre: RCMusket_backup\potff3_inst\angre_potff3.bat (legger potff2-utgaven tilbake).

## potff3 testet: krasj ved ny PotFF-kampanje
- filelog: alle kart 1-12 leses, MissionSea på havrutene, DLC_PIRATES.eco, felles skript, så EW_WORLD.lan/.dat/.qtx – krasj rett etter .qtx. Ingen Mission1_F08_1.eco lest.
- Forskjeller mot WorldMerge: (1) WorldMerge har missionscript for hovedspillets kart (1_F02, 1_F08_1, 3_A03_2, 3_b03_1, 5_A01, 5_A01_1, 6_A01_2, 6_b01, 6_b01_2, 6_b02) + DisableUseDynamicTeleports/LocationMask for 1_E02/1_F02; (2) ingen Barrier-linjer; (3) zoom 13/12; (4) WorldMerges quester bruker 1_E2/1_F2 der Update13 bruker 1_E3/1_F3 (begge kartene finnes).
- diag1 installert: samme oppsett, men PotFFs egne questfiler (TWII_DLC_SP1). Krasj = oppsett/verden; ingen krasj = sammenslåtte quester. Angre: RCMusket_backup\diag1_inst\angre_diag1.bat (legger potff3 tilbake).
- diag1 testet: ingen krasj, start i Vakhmaar, men ingen Dar Pha, vakter eller mellomsekvenser (ventet: bare PotFF-quester og ingen kartskript). Oppsett og verden er altså i orden; krasjen kom med de sammenslåtte questene.
- Hovedkampanjens eget oppsett ligger fast i Update13 Scripts\Campaigns\TwoWorlds2Campaign.eco (strenger): kartskript for 1_F03, 1_F08_1, 3_A03_2, 3_B03_1, 5_A01, 5_A01_1, 6_A01_2, 6_B01, 6_B01_2, 6_B02; 1_E03/1_F03 (tutorial-øya i 2.0) før skriptlista; questfilene TwoWorldsII.*.
- WorldMerges wm.dat: gestetabellen er IKKE flyttet (indeks 17-441 selv om PotFF-dialogene starter på 783), + 1 ekstra nullbyte på slutten. Spillet tåler altså feile indekser.

## potff4 — installert
- potff3 + hovedkampanjens kartskript, DisableUseDynamicTeleports og LocationMask 0x4 for 1_E03/1_F03, kartzoom 13/12 (som WorldMerge). Angre: RCMusket_backup\potff4_inst\angre_potff4.bat (legger diag1 tilbake).

- potff4 testet: krasj igjen rett etter EW_WORLD.qtx (nå etter at startkartet og helten var lastet).
- diag2 installert: potff4-oppsettet med hovedspillets egne questfiler (Quests\TwoWorldsII.*). Angre: RCMusket_backup\diag2_inst\angre_diag2.bat.
- diag2 testet: ingen krasj; kom ut av Vakhmaar, øya lå på kartet. Hovedspillets quester alene virker i PotFF-kampanjen.
- Sjekket: ingen like dialognavn eller linjenøkler mellom hovedspillet og PotFF; LOCATION-numre er per kart.
- diag3 installert: potff4, men dialogfila slik WorldMerge har den (gestetabellen ikke flyttet, = potff2). Angre: RCMusket_backup\diag3_inst\angre_diag3.bat (legger diag2 tilbake).
- diag2 presisert av Rancor: Dar Pha og tutorialen virket, kom seg ut av slottet.
- diag3 testet: krasjet også (gestetabellen var ikke årsaken).
- Funnet: spillet leser .qtx i bolker – GUILD, så alle NPC/LOCATION, så alle QUEST (hovedspillet, PotFF og WorldMerge har den slik). Vår fil hadde PotFFs NPC-er ETTER hovedspillets quester.

## potff5 — installert
- Questfila i riktig rekkefølge: GUILD, hovedspillets NPC/LOCATION, PotFFs NPC/LOCATION, hovedspillets quester, PotFFs quester (samme linjer som før). Byggeskriptet stopper hvis en NPC/LOCATION står etter questene.
- Angre: RCMusket_backup\potff5_inst\angre_potff5.bat (legger diag2 tilbake; diag3 ligger også der).
- potff5 testet: ingen krasj, start i Vakhmaar (øya/PotFF ikke sjekket).
- PotFF original: StartLevel 12_A01, CampaignChapter 6 -1; startquest Q_6505 (FIND_PLACE 12_A1 -> mellomsekvens SC5998 + NPC_6500). Vi bruker CampaignChapter 0 -1 (hovedspillet).
- diag4 installert: potff5 med StartLevel 12_A01 (PotFFs start) for å teste PotFF-delen i den sammenslåtte verdenen. Angre: RCMusket_backup\diag4_inst\angre_diag4.bat (legger potff5 tilbake).
- diag4 TESTET: virker. PotFF-kampanjen starter med mellomsekvensen med en gang på 12_A01, hele verdenskartet synlig. PotFF-questene starter også med CampaignChapter 0.

## Veien til PotFF (Rancor 31.12)
- Man skal kunne teleportere til teleporteren der PotFF starter, og da skal PotFF-kampanjen starte. Ikke seile dit før en questlinje er gjort.
- Senere: en gjenstand i Captain Teals kiste som man gir portvakten i vår nye piratleir på Alsorna; da får man kjøpe sitt første skip.
- PotFFs innledning: start på 12_A1 (Q_6505 FIND_PLACE 12_A1 -> SC5998), Q_6504 gir armbåndet, viser/åpner teleporteren Kanger Bay (7_C01, MARKER_TELEPORT_GLOBAL_START 2, TEL_7_C01_0_2) og flytter helten til merke 1 på 7_C1. Q_617 = HERO_TELEPORT til merke 617 på 12_A1.

## potff6 — installert
- potff5 + skjult quest Q_99001 (som Q_1: tatt fra start, ikke i questloggen): viser og åpner Kanger Bay-teleporteren fra start; FC GO 1 7_C1 (landingsmerket ved teleporteren) -> tar Q_617 -> helten til 12_A1 -> PotFF starter som i diag4. Start i Vakhmaar som før.
- ANTATT: GO-merke 1 på 7_C1 er samme merke som Q_6504 lander helten på, ved teleporteren.
- Angre: RCMusket_backup\potff6_inst\angre_potff6.bat (legger potff5 tilbake; diag4 ligger også der).
- potff6 TESTET (01.01): virker. Hovedspill og PotFF i samme verden, begge øygruppene på kartet, teleport til Kanger Bay starter PotFF-kampanjen, questloggen viser quester fra begge. Testet med konsoll: twoworldscheats 1 + ec.addobjecttoinventory personal_teleport 1.

## Saint Lucia (Rancor 01.01)
- Plassering: ved siktekorset på verdenskartet (skjermbilde 01.01), sørøst for Antaloor i åpent hav.
- Saint Lucia har interiører, blant annet en detaljert bar. Den skal man kunne gå inn i.
- Plan: egen kartgruppe (nytt gruppenummer) med egen Map-linje i kampanjeoppsettet (ikke overta 7_D03 som testøya), interiørene som eget lag (slik PotFF har 8-12), dører koblet med teleportmerker. RC-nivåfilene ligger ikke i rc_graphics.wd (0 .lnd der); må finne RC-arkivet med nivåene.
- Saint Lucia i RC = kartgruppe 3: ruter 3_B02, 3_C02, 3_B03, 3_C03 (2x2, bokstav = kolonne, tall = rad) + interiør 3_B02_2 (EnvSnd: "santa lucia tavern"). RC-nivåene ligger i RC wdfiles\levels.wd (lokal kopi i /mnt/user-data/uploads/Vendetta.../wdfiles/levels.wd).
- TW2-gruppestørrelser (TW2 Levels.wd): 1 = A-J x 1-8, 3 = A-C x 1-3, 6 = A-E x 1-4, 2/4/5 = 1 rute. Map-linja plasserer rute A01 på (kol, rad).
- Kartet (skjermbilde 01.01) tilpasset med de to kjente teleporterne: x = 430 + (kol-13)*51, y = 217 + (rad-14)*48 (Kanger Bay 7_C01 og 5_A01 treffer nålene). Siktekorset = kol ~24, rad ~19.7.
- Forslag: 3_B02 på (23,19), dvs. ny gruppe med A01 på (22,18); øya dekker kol 23-24, rad 19-20. Tegning: docs/saint_lucia_plassering.png.
- SL steg 1 (01.01): RC-sektorene hentet (3_B02 og 3_B02_2 fra update0.wd = nyeste, 3_B03/3_C02/3_C03 fra levels.wd). tools/saint_lucia/rcsect.py leser alle fem: lndconv.parse_rc pluss
  - veilista (RC 0x79a890/0x86ccf5): per vei 5 u32, 3 strenger (teksturer), 4 u32 (siste = antall punkter), punkter à 40 byte, ffffffff. Byen har 17 veier.
  - lyslista (0x795bd5): per lys 100 byte, streng (projektortekstur, ofte tom), u32, float. Byen har 108, tavernaen 149.
  - interiører (hode-byte 16 = 1): tomme rutenett, ingen 8-byte vannhale når det ikke er væsker, tomt 512-rutenett.
  - Veier og statiske lys blir foreløpig ikke med til TW2 (lndconv skriver begge listene tomme). Bygningene er objekter og kommer med.
- SL: TW2-interiør (mal Levels\Map_6_A03_1.lnd / 3_A03_1, fra TW2 Levels.wd): hode-u32 nr. 3 = 1, tomme rutenett, ingen vannhale (som RC). TW2 har også lyslista i sektorer: TW2-lys = 4 + 4 + 12 floats + 8 u32 + streng (92 byte med tom streng; TW2-leser 0x5bc895/0xafbb5e/0x441d44/0xa5df04). RC-lys (100 byte + streng + 8) må oversettes felt for felt for at tavernaen ikke skal bli mørk. Veilista i TW2: 0x5c2925.
- SL steg 2 (01.01): tools/saint_lucia/make_sector.py bygger én TW2-sektor fra én RC-sektor: interiørflagg (TW2 hode-u32 nr. 3 = 1, tomt 16-byte-rutenett), lys oversatt RC -> TW2 (samme felt t.o.m. kjeglevinkel; RC u17 = flagg (& 0xfff), u18 = type som TW2; TW2-intensitet = RC/4 innenfor 0.25-1.1 (ANTATT); projektorteksturer tatt ut), veier tomme. Tavernaen uten objekter: TW2s egen leser (emulator) leser hele sektoren med 149 lys til objektlista (samme sted som TW2s egen mal stopper).
- Neste hinder: markørblokken (preblokka). Den er klassebasert i begge spill (TW2-leser 0x5a4e2c/0x57663b..., RC 0x77c3c0/0x746977...). RC-markøren har en ekstra u32 etter byten og én streng der TW2 leser to. Tavernadøra (MARKER_TELEPORT_DOOR_END / EXIT_START i RC-interiøret) står her, så den må oversettes. Foreløpig brukes TW2-malens markører (feil dører).
- SL steg 3 (01.01): markører oversatt. TW2-markør: klasse, nr, pos, vinkel (u8), streng parametre ("lock=8 ai=0"), streng visningsnavn ("King's Court Inn"), i32 rom (-1 ute, 1.. inne), id, 1. RC: klasse, nr, pos, vinkel, u32 (0, tas ut), én streng, i32 rom, id, 1. Rom-feltet betyr det samme (TW2s Map_3_A03 / 3_a03_2). Klasser TW2 ikke har (MARKER_SHIP_*, MARKER_LEAVE_SHIP) tas ut.
- Resten av TW2-interiørets preblokk: liste, bokser, u32, AI-stinett (8c98e4), u32, u32; TW2s egen 3_a03_2 har 0 bokser. Tavernaen får alt tomt (32 nullbyte). TW2-leseren i emulator leser hele tavernaen (9 markører, 149 lys) fram til objektlista.
- Dørparene: ute 3_B02 DOOR_START 1/2 og LOCKED_DOOR_START 1/3, EXIT_END 1-4 <-> inne 3_B02_2 DOOR_END 1/2 (rom 1 = tavernaen), LOCKED_DOOR_END 1/3 (rom 2/3), EXIT_START 1-4.
- SL steg 4: tools/saint_lucia/make_sl_indeks.py + hent_saint_lucia.ps1/.bat (som bombe-skriptet, følger modeller -> teksturer, deler utdraget i samlet_N.bin à 350 MB). 946 startfiler (modeller, partikler, terrengteksturer for alle fem sektorene). Lagt i spillmappa; brukeren kjører hent_saint_lucia.bat.
- SL: første uttrekk ga samlet_1.bin 363 MB + samlet_2.bin 203 MB (1573 filer: 1004 modeller, 532 teksturer, 37 partikler; 1 tekstur mangler i RC). samlet_2 overført; samlet_1 ble tidsavbrutt gang på gang. hent_saint_lucia_b.* lager samme uttrekk i deler på 120 MB (RCMusket_staging\saint_lucia_b). tools/saint_lucia/pakk_ut.py pakker ut og sjekker sha.
- SL: saint_lucia_b overført (5 deler à ≤126 MB, hver tok 1-2 forsøk à 3 min) og pakket ut til /home/claude/slx: 1573 filer, 839 MB, sha og størrelse stemmer for alle.

## sl1 — installert (02.01)
- Saint Lucia som kartgruppe 30 med rute A01 på (23,19): potff7 = potff6 + `Map = 0 30 23 19`. RC 3_B02 -> Levels\Map_30_A01.lnd (bare terreng, RC-teksturer, markører/dører, ingen objekter ennå: byens objektliste har en ukjent blokk foran seg), RC 3_B02_2 -> Levels\Map_30_A01_2.lnd (tavernaen med objekter, 149 lys, 9 markører). Ruter B03/C02/C03 ikke med ennå.
- Tavernaen: 1453 RC-objekter; MID_S/MID_W (+MID_W_SHADOW, MID_MESH_LIGHT, MID_PHX som faste MID_W) beholdt; RCs NPC-er, rotte, partikler (lys-flammer/røyk) tatt ut. 86 modeller, 111 kollisjonsfiler (synlig LOD-0 kokt med TW2s PhysX, som testøya). Filer TW2 selv har med samme navn sendes ikke med.
- assets._chunks: degenererte trekanter (samme punkt to ganger) ga feil indeks; rettet (punktlista uten dubletter). Samme resultat for vanlige modeller.
- TW2s leser i emulator: Map_30_A01 leses helt til slutt; tavernaen til objektlista.
- Filer: WDFiles\Mods\ZZ_EWStLucia_1..4.wd (ny), ZZ_EWWorld_1.wd = potff7. Angre: RCMusket_backup\sl1_inst\angre_sl1.bat (flytter StLucia-arkivene ut, legger potff6 tilbake).

## dyr1 – RC-lyder til krabber og papegøyer (pågår)
- TW2 kobler dyr til lyd via felt 4 (referanse til et SNDSET-objekt), f.eks. PARROT_01 → SNDSET_PARROT = [0,0,VOICE_PARROT_IDLE,VOICE_PARROT_DEATH,0,0,VOICE_BIRD_FLY]. VOICE_* = [cue-navn,255,min,maks,0,150].
- Spor (fra SNDSET_WASP/WOLF): 0 = bevegelses-/løkkelyd, 2 = idle, 3 = død, 4 = treff, 5 = angrep, 6 = flyging.
- Plan: egen lydbank med RC PARROT_IDLE (21), PARROT_HIT (2), PARROT_DEATH (1), FLYING (10) og INSECT_MOVE_2_LOOP; nye VOICE_RC_* + SNDSET_RC_PARROT/SNDSET_RC_CRAB; papegøyeklassen og ZZ_RCCrab peker på dem.
- Steg 1: hent_dyrelyd.bat (i spillmappa) henter 35 OGG-filer (1,9 MB) fra RC til RCMusket_staging\dyrelyd. Leser bare. KJØRT.
- dyr1 INSTALLERT (tools/dyrelyd/make_dyr.py): SOUNDDATA\RCDyr.idx/.asncdat/.database (cues RC_PARROT_IDLE/HIT/DEATH/FLY, RC_CRAB_MOVE; TW2-hode, siste float = lengste fil) og WDFiles\Mods\ZZ_RCDyr_1.wd (ZZ_RCDyr.par: RC_PARROT = PARROT_01 med SNDSET_RC_PARROT, RC_CRAB_01/02 = krabbene med SNDSET_RC_CRAB + krabbefilene). Alt nye filer. Angre: RCMusket_backup\dyr1_inst\angre_dyr1.bat.
- ANTATT: spillet finner nye lydbanker i SOUNDDATA selv (som RCMusket); spor 0 spilles som løkke (som vepsens summing).

## sl1-test og sl2 (diagnose, 02.01)
- sl1-test: `jump 30_A01_2` gjør ingenting. `jump 7_C01` virker (Kanger Bay). Gruppe 30 blir altså ikke registrert; PotFF-gruppene blir det.
- BEVIST (exe): `jump <navn>` (0x741cc0) -> 0x413560 tolker «%d_%c%d_%d» og slår opp (gruppe, kolonne, rad, under) i tabellen 0xd6d994 (0x413520). Ikke funnet -> prøver «%d %d %d» -> gjør ingenting, uten melding. Tabellen fylles bare av nivåobjektets koordinatsetter 0x56d890 -> 0x415150.
- Levelhodene ligger ikke i sektorfila (hodet har ingen gruppe/rute). Map_LevelHeaders.lhc (Update11/12/13) har bare hovedspillets 127 nivåer, men PotFF registreres likevel, så .lhc er ikke kravet.
- Forskjeller PotFF vs. vårt: PotFF-arkivet har flagg 3 i wd-hodet (u32 @0x20; Graphics 4, Update11 4, Update12/13/20 3; våre Mods-arkiver 1), og gruppe 7–12 mot vår 30.
- sl2 (diagnose): ZZ_EWStLucia_1.wd med flagg 3 og samme bynivå også som Levels\Map_13_A01.lnd; config får `Map = 0 13 2 2`. Begge virker = flagget. Bare 13 virker = gruppenummeret. Ingen virker = noe annet (f.eks. MipMaps).
- Backup/angre: RCMusket_backup\sl2_inst\angre_sl2.bat. INSTALLERT 02.01 01:00.
- sl2-test (01.07): hverken `jump 30_A01` eller `jump 13_A01` virker, og det er ingenting der når man går til plassen. Flagget og gruppenummeret er altså ikke årsaken.
- Funnet: World Merge legger nye grupper (13–24) i et vanlig Mods-arkiv med flagg 1, og de virker der. Forskjellen mot oss er at WM har med kartbilder for hvert nivå (Levels\MipMaps\Map_<g>_<rute>@0..3.dds). exe: 0x578e25 teller slike filer for et nivå.
- Havkanten ved PotFF (skjermbilde 01.05): PotFF-nivåenes vann ligger lavere enn hovedspillets hav (Map_sea.lnd), så det blir en vegg der de møtes. WM har ikke løftet PotFF-nivåene. Må måles og løftes før man kan seile mellom dem. Ikke påbegynt.
- `hero.move.fastrunspeed` finnes i exe-en (innstilling, ikke kommando).
- sl3 (diagnose, INSTALLERT): ZZ_EWDiag_1.wd = WMs Map_15_A01 som Map_13_A01 med sine kartbilder + de samme kartbildene som Map_30_A01@0..3. ZZ_EWStLucia_1.wd tilbake til sl1. Config som sl2. Begge virker = kartbildene manglet; bare 13 = sektorfila vår er feil; ingen = registreringen/configen. Angre: RCMusket_backup\sl3_inst\angre_sl3.bat.
- sl3-test (01.16): ingen jump virker. Rancor fant testøya igjen (kartet viser en tom rute øst for PotFF-øya; øya er der i spillet og lager veggen i havet).
- Sjekket: ingen aktive arkiver har testøya eller noen Levels-filer (alle ZZ_RCIsland_* ligger i RCMusket_backup; WDFiles\Mods har ingen nivåer utenom St Lucia/Diag). Ingen nivåcache i AppData\Local\Two Worlds II.
- ANTATT: lagringen har med seg nivåene (slik de var da den ble lagret), så en gammel lagring gir gammel verden: testøya finnes, gruppe 13/30 finnes ikke. Test: nytt spill, så jump.
- sl3 i NYTT spill (01.24): alle jump virker (30_A01 Saint Lucia med bare terreng, 13_A01, 7_D03). BEVIST: nye nivågrupper krever nytt spill; en eldre lagring har verdenen slik den var.
- Testøya på 7_D03 i nytt spill: filelog (00:38) viser at spillet leser par-filene fra de gamle testøy-arkivene (ZZ_RCSkonnertKanon/Skall/Enkel/Dekk/Dekk2/Vant/Var, ZZ_RCCrab) og Levels\MOD\Map_RC_37_B02.lnd (exe-en gud1 har fortsatt omdirigeringen 7_D03 -> den fila, 0xa166d1). De ligger bare i RCMusket_backup\opprydding_2026-12-24\WDFiles\Mods. ANTATT: spillet laster en mappe med samme oppbygning som WDFiles\Mods. Den store tomme ruta på kartet er trolig Saint Lucia-terrenget (eget vann i RC-høyde).
- park1: parker_gamle_mods.bat (i spillmappa) gir mappa navnet WDFiles_parkert. Angre: angre_parker_gamle_mods.bat. Sletter ingenting.
- Lærdom: backup-mapper må aldri hete WDFiles\Mods.
- Rettelse (Rancor 01.58): PotFF ligger i riktig høyde. Det som ligger i feil høyde, er den store ruta (Saint Lucia eller en rest av testøy-terrenget). Testøya med alle RC-objektene lå i riktig høyde (make_island).
- Neste: park1 + nytt spill. Er ruta fortsatt feil, er det Saint Lucia -> sammenlign make_sector (maler tw_Map_6_A03_1/3_A03 m.fl.) med make_island og rett vann/terrenghøyde der.
- sl1/sl3 i spillet (Rancor 02.00): Saint Lucia nådd med jump; terreng uten props (som forventet). Et interaksjonsikon i lufta (RCs dørmarkør, huset mangler) tok helten inn i tavernaen 30_A01_2: BEVIST at dørkoblingen ute -> interiør virker uten ekstra arbeid. Tavernaen: mørkt rom, noen lyskilder og en liten båt synlig; resten av 1453 objekter/86 modeller vises ikke.
- Neste for tavernaen: skjermbilde med/uten lys, og filelog.txt rett etter besøket (uten omstart) for filer som ikke finnes.
