# Kartlegging: selgere (vendors) i TW2, for en skipshandler (27.12)

Rancor: «finn ut hvordan vendors funker. vi må lage en ny type vendor, som kan selge crew, kanonkuler etc.»

## Hvordan TW2 gjør det (BEVIST statisk)
- Selgerne er vanlige NPC-enheter (`SHOPKEEPER_01..16`, `NPC_TRADER_01/02`, `MERCHANT_*` i TwoWorlds.par, 53 felt som andre NPC-er). Det er ingen egen «butikk-klasse».
  Det som gjør en enhet til selger, er at den får en butikk påkoblet.
- Varene og butikktypen settes av spillets skript `Scripts\Campaigns\Missions\TwoWorlds2Shops.eco` (x86-kode). Funksjonene er CreateShopUnit, CreatePotionShop, GetShopType, GetPriceType, CountItemsWithPriceType.
  Varene velges etter prisgruppen på gjenstandene (`PRICETYPE1/2` i .par).
- Motoren har egne funksjoner for dette. De brukes også av konsollkommandoene `ec.*`, som virker på valgt enhet (0x4f16d0):

| Konsollkommando | Format | Motorfunksjon |
|---|---|---|
| ec.CreateUnitShop | `%d %d %d` (standard 1 1 1) | 0x8af360(enhet, a, b, c) |
| ec.EnableShop | streng | 0x8af530(enhet, arg) |
| ec.AddObjectToShop | `%s %d %d` (navn, antall, ?; standard 0, 1) | 0x8b5bf0(enhet, navn, n1, n2) |
| ec.RemoveAllObjectsFromShop | – | 0x8b5ef0(enhet) |
| ec.SetUnitShopCanBuy / CanSell | – | (0x73ecb0 / 0x73ed10) |
| ec.IsObjectInInventory | – | (0x742dd0) |
| ec.RemoveObjectFromInventory | – | (0x742e60) |

- Altså kan exe-koden vår lage en selger selv: lage en NPC med sektorens 0x59b250 (som fiendeskipene), koble på butikk med 0x8af360 og legge inn varer med 0x8b5bf0.
  Handelsvinduet, prisene og gullet er TW2s egne.

## Det som må lages
1. **Nye gjenstander i .par** (klonet fra en enkel ting, for eksempel en pil eller nøkkel, med egen ikon og pris):
   `RC_MANNSKAP` (hyrekontrakt for 1 mann) og `RC_KANONKULE` (stabel med kuler). Senere `RC_KJETTINGKULE` og andre.
2. **Exe-koden leser inventaret:**
   - Mannskap: antallet kontrakter helten bærer, legges til mannskapet (eller brukes opp når han går om bord). I dag kommer mannskapet fra skip.ini `[mannskap] antall`.
   - Kanonkuler: hver bredside bruker kuler fra inventaret. Uten kuler kan man ikke skyte. I dag er kulene uendelige.
3. **Selgeren:** en egen NPC (for eksempel klonet `NPC_TRADER_01` → `RC_SKIPSHANDLER`) som får butikken med disse varene. Den plasseres ved en havn, eller lages med `Create` for testing.

UKJENT: argumentene a/b/c til 0x8af360 og n2 til 0x8b5bf0 (krever avgrenset disassembly), om en butikk som er laget i løpet av spillet, blir lagret i lagrede spill, og hvordan TW2 henter ikon og navn for en ny gjenstand.

## Tillegg 28.12 – argumentene (statisk, BEVIST)

- `0x8af360(unit, a, b, c)` → `unit->0x5174f0(a, b, c, 0)`. Lager butikkobjektet (0x264 byte, ctor 0x5419b0)
  bare hvis `unit+0x198 == 0`. a lagres som word på +0x18, b på +0x1c, c på +0x20. Betydningen av a/b/c: UKJENT
  (konsollens standard 1 1 1 brukes).
- `0x8b5bf0(unit, navn, n1, n2)` → `unit->0x5008f0(item, n1, n2)` → `shop->0x540f80(item, n1, n2, unit+0x18c, 0)`.
  n2 er antall og må være > 0 (ellers ingenting). n1: ANTATT flagg (konsollens standard 0).
- Altså: `ec.CreateUnitShop` først, så `ec.AddObjectToShop NAVN 0 ANTALL`.
- Enkle stablebare gjenstander i .par har 52 felt (f.eks. LOCKPICK). Navn står i Language.wd →
  `Language\GAME_DATA.lan` (LAN-format: id som ascii, tekst som UTF-16).

## Runde 24 – vendor steg 1 (28.12)

- `ZZ_RCVendor_1.wd` (tools/vendor/make_vendor.py): RC_SHIP_VENDOR («Ship Chandler», klon av NPC_TRADER_01, RC-sjømannen MANN_[1-6]),
  RC_CANNONBALL («Cannonball», klon av LOCKPICK, RCs CANNONBALL.vdf ×3, CANNON_02-teksturene, pris 2), RC_CREW («Crew Contract», TW2s rull, pris 60).
  Navnene i `Language\GAME_DATA_RCVENDOR.lan` (spillet leser `Language\*.lan`).
- Exe (fiende.c c_vend, make_fiende17.py): Create-kroken 0x8f6d54 → vendstub. RC_SHIP_VENDOR uten butikk får 0x8af360(1,1,1),
  0x8b5bf0 for kuler/mannskap (skip.ini [handel] kanonkuler=300, mannskap=20) og 0x8af530(1). 251/251 PASS.
- TW2 tegner inventarikonet ut fra 3D-modellen (ANTATT): derfor RCs kanonkulemodell, ikke 2D-ikonet fra ship_icon.dds.
- Ikke gjort ennå: kulene brukes ved skudd, kontraktene blir mannskap.

- 24b (00:20 «kan ikke samhandles med»): c_vend kaller også 0x8b26e0(unit, 0) = ec.SetIsDialogUnit 0 (unit+0x360), som byens handelsmenn (0x6069a0). Uten det er +0x360 negativ og NPC-en er ikke en samtaleenhet.

- 24c (00:28 «ikonet dukker opp, men ingenting skjedde»): samtale (0x62e9..) kaller unit+0x3f4 ->vt+0x54(helten); handleren har ikke noe samtaleobjekt. Krok 0x62ea84 -> talestub -> c_tale: RC_SHIP_VENDOR med butikk -> 0x85fa50([spiller+4], 0, unit) som ec.OpenHeroDialog (0x747ec6), retur 1. 254/254 PASS.

- 24d (00:40 «vinduet popper opp umiddelbart, umulig å lukke, butikken tom»): 0x62e980 kalles også for markøren (0x657405, setter markør 0x64). c_tale åpner nå bare når returen er 0x64dead/0x64df91 (trykket) og den som snakker er helten, høyst hvert 2. s. Logg RCMusket\vendor.bin: m VEND, laget, butikk, antall varer etter lag/vare1/vare2 (butikk+8), nett-flagg, kall, åpnet, siste retur, tid. 259/259 PASS.

- Logg fra 24d-testen: laget 2, butikk 1, varer 0 -> 1 -> 2, nett 0. Varene kommer inn; vinduet i 24c var ikke butikken (ANTATT). Trykket nådde ikke c_tale med retur 0x64dead.
- 24e: vendor.bin har nå de 6 første ulike returadressene til 0x62e980 for handleren (r[6][2] = adresse, antall). 259/259 PASS.

## Krasj i Bayan (28.12)
- Også med runde 23 (exe lik runde23, ZZ_RCVendor_1.wd ute av Mods): krasjer fortsatt, og sektoren lastes mange ganger. Siste krasj skrev ingen kanon_krasj.bin. Runde 24 er utelukket.
- Neste: test_uten_mods.bat (alle Mods\*.wd til RCMusket_backup\mods_parkert) + vanlig TwoWorlds2.exe; legg_mods_tilbake.bat.

- Bayan-krasjet var LOD-fiksen (parameters\AutoexecGame2.con); flyttet til RCMusket_backup\lod_fiks. Runde 24e lagt tilbake.
- 0x605a60 er bygningsoppsett i landsbyen (0x6059b0, flagg 0x80000), ikke trykk -> vei 1 forkastet.
- 24f (01:27 «det er space»): c_tale åpner handelsvinduet (0x85fa50) når space går fra sluppet til trykket mens markørsjekken kjører for handleren med helten, høyst hvert 1. s. 260/260 PASS.

## 24g – spillets varetabeller (01:36 «han hadde ingenting til salgs»)
- BEVIST: butikkens type (word +0x18 = 1. arg til 0x8af360) slås opp i tabellen 0xd7cbb4 (0x53f940), bygd fra par-poster med felt 0 = 16385 (SP_*, 0x542fb0). SP-felt: 1 butikktype, 2 pristype, 3 prosent, 4 ?, 5-6 min/maks. Gjenstandens pristype: felt 27 (52-felt), felt 29 (våpen/klær). Type 1 fantes ikke -> tom butikk.
- Butikktype 50 med SP_RC_SHIP_01-03 (pristype 91 kanonkuler 100-200, 92 mannskap 5-10); RC_CANNONBALL felt 27 = 91, RC_CREW = 92. Exe: 0x8af360(o,50,1,1), ingen AddObjectToShop. 260/260 PASS.

- 24g-test: butikken hadde bare attributtkrystaller (pristype 37 = PRICETYPE1 [0x8001, 37, 1, 0, 0], ANTATT lagt i alle butikker).
- 24h: butikktype 50 + AddObjectToShop for RC_CANNONBALL/RC_CREW igjen. ANTATT: 0x53f940 slår opp hver innlagt vare (+0x28-lista) i typens tabell; uten innlagte varer bare PRICETYPE-varene. 260/260 PASS.

- 24h-test: fortsatt bare krystaller. Logg: type 50 funnet (typedef 0x360f97c0), 2 varer i butikklista, nett 0.
- 24i: etter AddObjectToShop kalles shop->0x53f940(1), som når en butikk lastes fra lagring (0x540f6d). ANTATT: pris/antall settes bare av 0x53f940, og konstruktøren kjørte den før varene var lagt inn. 260/260 PASS.

- 24i-test: fortsatt bare krystaller. Logg: 2 varer (shop+8), 4 i typelista (shop+0x2c), typedef funnet.
- World Merge (Downloads\Worldmerge_1.4a_setup.exe, pakket ut med innoextract, ikke kjørt): samme TwoWorlds2Shops.eco og SP-poster som originalen. Handelsmennene (SHOPKEEPER_xx) er plassert i nivåfilene (.lnd) med editoren.
- 24j: pristype 65/66 i stedet for 91/92 (bare vendor-pakka). ANTATT: hyllene fylles fra en samling per pristype som ikke tar med pristyper over 90.

- Klassene SHOPKEEPER_01-16/MERCHANT/NPC_TRADER har ingen butikktype i klassen (forskjell: modell, penger, felt 9/25-28/44). Butikktypen settes per plassering.
- 24k: butikktypen fra skip.ini [handel] butikktype (standard 50); satt til 11 (55 SP-grupper) for å teste om handleren får vanlige varer. 260/260 PASS.

- 24k-test: med butikktype 11 hadde handleren «masse varer». BEVIST: handleren (Create + 0x8af360 + 0x53f940(1) + space-kroken) virker som en ekte handelsmann.
- 24l: SP_RC_SHIP_04 = dirker (pristype 38) i butikktype 50 som kontroll, skip.ini butikktype=50. Dirker men ikke kanonkuler = gjenstander fra egne par-filer er ikke med i samlingen.

## 24m – innholdsflagget (28.12)
- 24l-test: krystaller og dirker, ingen kanonkuler/kontrakter. BEVIST: SP-postene våre leses, men gjenstander fra par-filene våre tas ikke med.
- BEVIST: andre tall i par-hodet (offset 8) er innholdsflagget: TwoWorlds.par 1, PotFF 2, NET_ADV 4, TwoWorlds_DLC2.par 16, våre 8. CAMPAIGN_CONFIG_*.txt har `ParametersContentFlag` («shop, random etc. parameters: base + DLC»): DLC2 0x11, World Merge/PotFF 0x3.
- 24m: ZZ_RCVendor.par får flagg 1 (h=(0,1)), pristype 91/92, uten kontrollrad. ANTATT: våre andre par-filer (musketter, pirater, skonnert) har samme flagg 8 og er derfor ikke med i butikker eller tilfeldige gjenstander.

- 24m-test (skjermbilde 12:46): BEVIST. Butikken har Cannonball (191) og kontrakter (9), pris 1, men ikoner med «?». Innholdsflagg 1 var løsningen.
- 24n: inventarikoner fra RC (ship_icon.dds-celle 0,0-256,256 for kula; hodeskalle med hatt fra BOARDING.dds, rombemaske, for mannskap) som Textures\INV\MODELS\MOD\RC\<modell>.dds, 256x256 DXT5 som musketikonene. RC_CREW har modellsti MOD\RC\CREW_CONTRACT.vdf (kopi av kula).

- 24n-test (12:51): «det funker» (ikonene vises).
- 24o: grunnpris kule 350, kontrakt 1000 (butikken viste 1 for 2 -> ANTATT halv pris; mål ca. 175 og 500). Navn i spillet: «Shipwright».

- 24p (12:56 «kjøpes i bulk», «x100 på item ikonet»): RC_CANNONBALL = «Cannonballs (x100)» (pris 35000, 3-8 pakker), RC_CREW = «Crew Contract (x5)» (pris 5000, 2-5 pakker). «x100»/«x5» oppe til venstre på ikonene. Senere forbruk: 1 pakke = 100 kuler / 5 mann.

## Runde 25 – kanonkulene brukes (28.12)

- Spillerens bredside (`skudd`, make_fiende17.py) kaller `c_kuler(side)` via pekercella FKULE = FCODE+25 (4 ubrukte nop-er etter hopptabellen; ingen ny stubbe, slik at fiendekoden fortsatt slutter før .t2 på 0xf14240).
- `c_kuler`: 3 kuler per side. Tomt magasin -> én pakke RC_CANNONBALL tas fra inventaret med spillets egen `hero->0x6481b0(id, -1, 1)` (samme kall som RemoveObjectFromInventory ved 0x8b4aff; sub < 0 = hvilken som helst, BEVIST i 0x631d90) og gir 100 kuler. Ingen pakker -> ingen salve, tørt klikk (dry.wav).
- Finnes ikke klassen RC_CANNONBALL (vendor-pakka mangler), er kanonene gratis som før.
- skip.ini `[kanonkuler] paa=1 per_side=3 per_pakke=100`.
- Magasinet (0–99 kuler) lagres ikke i lagringen (ANTATT).
- Funnet underveis: den gamle størrelsessjekken (`< 0x1000`) slapp gjennom at fiendekoden overlappet .t2. Sjekken bruker nå C2ADR.
- Emulator: 267/267 PASS. Installert med backup i `RCMusket_backup\Skonnert_runde25_inst`, angres med `angre_runde25.bat`.

## Runde 25b – magasinet i HUD

- Den eksisterende HUD-kroken (0x80ceeb, `c_hudv`) setter ved roret L[3] = per_pakke og L[12] = kuler i magasinet. Spillet tegner da HUD-element +0x2d8 (verdiene fra HUD+0x548/+0x544; ANTATT den blå kula) som magasinet.
- Tomt magasin (0) betyr at kula ikke tegnes. Magasinet lastes først ved første salve.
- skip.ini `[kanonkuler] hud=1`. Emulator: 269/269 PASS. Angres med `angre_runde25b.bat`.

## Runde 26 – kamera ved roret og Tab i stedet for hold-S (28.12)

- Rancor: piltastene har aldri zoomet, og Tab (Pirat-DLC-ens tilbakestilling til vannet) sendte kameraet ut.
- BEVIST: TW2s kameraavstand er den målte avstanden mellom kamera og mål (0x4e4d02), og den kappes bare ovenfra av maks (0x4e4d29, `[esp+0x48]` = BoatZoomMax). Vi satte maks = kz (start 250), så piltastene bet først når kz kom under den faktiske avstanden. Etter Tab falt kameraet ut til maks.
- Krok 0x4e4d29 -> `camstub`/`c_kamz`: ved roret settes avstanden `[esp+0x70]` og maks `[esp+0x48]` til kz. Første frame ved roret tar kz den avstanden kameraet allerede har. Nærmeste er 40.
- «Hold S i 3 s» (skip2, `losne`) er slått av med 5 nop på 0xf112c9. Ryggingen med S er urørt.
- Emulator: 274/274 PASS. Angres med `angre_runde26.bat`.

## Runde 26b – spillets zoommål (28.12)

- Spilltest 26: Tab satte fortsatt kameraet ut. Zoom inn virket etterpå, men ikke zoom ut.
- BEVIST: 0x4e4d29 er bare kameraets oppstart. Den gang for gang kjører den ved modusskifte, f.eks. Tab. Hver frame legges musehjulet til zoommålet 0xdd8314 (0x4e6e9c), 0xdd82e8 glir mot det med 3/s, og avstandsfjæra 0xdd85b8 settes fra 0xdd82e8 (0x4e6fe2).
- Ny: ved roret skrives kz til 0xdd8314 hver frame. Første gang ved roret tar kz spillets zoommål. Siden huskes kz, også etter Tab.
- Emulator: 275/275 PASS. Angres med `angre_runde26b.bat`.

## Runde 26c – kameralogg og krasjen 14:15 (28.12)

- Spilltest 26b: piltastene virker fortsatt ikke. Spillet krasjet.
- Krasjlogg (`kanon_krasj.bin`): c0000005, eip = 0x10, returadresse 0xad90eb. Motorens løkke 0xad90c0 (kalt fra hovedløkka 0x460c23) kaller `vt[0](0)` på hvert objekt i lista [x+0x7928]. Et objekt der hadde en ugyldig vtabell (første post 0x10), trolig et objekt som allerede var frigjort. Ingen av våre adresser ligger på stakken. Fiendeloggen viser sektorbytter rett før. UKJENT om det har med oss å gjøre.
- 26c: `RCMusket\kamera.bin` (104 byte, hvert 250. ms ved roret): kz og spillets kameraverdier før (f[0]) og etter (f[1]) at vi skriver: 0xdd8314, 0xdd82e8, fjær +0xc/+0x10, 0xdd82d8, 0xd71918, 0xd7191c, 0xd71758. cam.mount.zoom.max 0xd7191c settes nå også til kz ved roret (tilbake ved avstigning).
- Runde 18s ubrukte HUD-felt (htex/hco/hl) i data er byttet med kameraloggen.
- Emulator: 275/275 PASS. Angres med `angre_runde26c.bat`.

## Runde 26d – kameraet helt ut ved roret, ingen zoom (28.12)

- Kameraloggen fra 26c (329 poster) viste at alle spillets zoomverdier fulgte kz (0xdd8314, 0xdd82e8, fjær, min og begge maks = 151), men kameraet flyttet seg ikke. BEVIST at disse verdiene ikke styrer hvor skipskameraet står.
- Kameraets plassering 0x4e4d8f regnes fra den målte avstanden `[esp+0x20]`, ikke fra den kappede `[esp+0x70]`. Det forklarer at Tab (kameraet starter på nytt, langt unna) gir et utzoomet kamera.
- Rancor 14:29: dropp zoomen og la kameraet være helt ute. kz er nå skip.ini [kamera] avstand (350). Piltastene er av. Kamerastarten får `[esp+0x20]`, `[esp+0x70]` og `[esp+0x48]` = 350. `kamera.bin` teller kall til kroken (k1).
- Emulator: 271/271 PASS. Angres med `angre_runde26d.bat`.

## Runde 26e – spillets eget kamera og kameradiagnose (28.12)

- 26d-loggen: kroken 0x4e4d29 ble aldri kalt ved roret (k1 = 0). Fire kameraforsøk har feilet. Rancor 14:57: fjern 26a–26d, legg inn en logg, ikke gjett mer.
- Fjernet: kroken 0x4e4d29, alle skrivinger til kameraverdier (0xd71918, 0xd7191c, 0xd71758, 0xdd8314) og blikkhøyden AddZOnBoat 0xd71788 = 60 (runde 17). Piltastene brukes ikke. Kamerafunksjonen 0x4e3b50–0x4eb600 og konstantene 0xd71700–0xd71a80 er byte-like originalen (kontrollert).
- Beholdt: «hold S» av (5 nop på 0xf112c9). Tab er Pirat-DLC-ens egen.
- Kameraloggen `RCMusket\kamera.bin` (bare lesing, hvert 250. ms fra første gang ved roret), 184 byte:
  - Hode `<7I6if`: m 'KAD2', n, T, vart, n0, tab (antall Tab-trykk), tprev, nb[6] (frames ved roret i gren 0 [0xdd5330], A [0xdd532c], B [0xdd5328], C [0xdd5514&&0xdd5538], D, og med [0xd71a48+modus*4]), best.
  - 4 bilder `<2I6f` (første ved roret, siste, før og etter største avstandshopp): T, flagg (bit 0–7 = 0xdd5330, 532c, 5328, C, 5324, 5314, 5318, 5334; 256 = a48, 512 = a70, 1024 = Tab, 2048 = ved roret, modus << 16), avstand² kamera 0xdd535c – mål 0xdd83dc, 0xdd82d0, 0xdd82e8, 0xdd8314, kamera z, mål z.
- Emulator: 270/270 PASS. Ingen kameraverdi endres med piler eller Tab. Styring, avstigning og skudd er urørt. Angres med `angre_runde26e.bat`.

## RCs skipskamera – kartlagt (28.12, ingen endringer)

- RC (game.exe) har 12 kameraoppsett med 38 innstillinger hver: Normal, Armed, Pistol, PistolCrouch, Crouch, Climb, Idle, Overturn, MiniGame, CurrMiniGame, HitHardRagdoll og **Ship**. Skipet har altså ett kameraoppsett. I tillegg finnes vinkelgrenser for kanonsikting forover og til sidene (`camera.ShipFrontCannonAngleLimit*`, `camera.ShipLeftRightCannonAngleLimit*`, verdier ikke funnet).
- Oppsettene ligger med 0xa0 byte mellomrom fra 0xf95d78. Ship-blokka ligger på 0xf96138. Standardverdier settes i koden 0x6a7a5b–0x6a9374, likt for alle oppsett: OffsetZ 15, OffsetX −4, OffsetXRun −1, MinAngleB −0,4, MaxAngleB 0,8, DefAngleB 0,2 (radianer), MaxZoom 23.
- `Parameters\autoexecCommon.con` (startup og update0 er like) overstyrer for skipet: `camera.Ship.OffsetZ 25.0`, `camera.Ship.MaxZoom 20`, `camera.Ship.MinLevelBelowLookAtPosZ 0`.
- Tolkning (ANTATT): et banekamera som ser på et punkt 25 enheter over skipet, litt til siden (X −4), 20 enheter unna, hellet ca. 11° ned (0,2 rad, mellom −23° og +46°). Det følger skipets retning og kan dreies med musa.
- UKJENT: forholdet mellom RCs og TW2s måleenheter, og om AngleARelative/AngleBRelative betyr at kameraet følger skipets kurs.

## Runde 26f – lesekrok der kameramatrisen sendes til motoren (28.12)

- BEVIST (statisk): 0x440470 sender den ferdige kameramatrisen 0xdd53bc (4×4, posisjonen på +0x30 = 0xdd53ec) til motorens kamera (`[esi+0x9c]` -> 0x711a90 ved 0x4404ba). Når matrisen er endret, kopieres den til 0xdd536c, og posisjonen til 0xdd535c (0x4404fc).
- Krok 0x4404b5 (`push 0xdd53bc`) -> `matstub` -> `c_kmat`. Den bare leser: teller kallene (nmat), kopierer matrisen (mat[16]) og målobjektets posisjon (`[0xdd8348]+0x658`). Matrisen endres ikke (emulator).
- `kamera.bin` er nå 264 byte: som i 26e (184 byte), pluss nmat (u32 på 184), mat (16 float på 188) og obj (3 float på 252).
- Emulator: 273/273 PASS. Angres med `angre_runde26f.bat`.

## Runde 26g – kameraet lenger ut ved roret (28.12)

- 26f-loggen: matrisekroken 0x4404b5 kjørte 5418 ganger på omtrent 90 s, altså hver frame (5137 frames ved roret). BEVIST at dette er stedet kameraet går gjennom hver frame, i motsetning til 0x4e4d29.
- Matrisen (siste kopi, tatt etter at Rancor gikk fra roret): ren dreining om vertikalaksen (rad 0/1 = (0,816, 0,578)/(−0,578, 0,816), rad 2 = (0,0,1)), posisjon på rad 3. Kameraet sto 37,9 fra objektet det følger og 25 lavere.
- Rancor 19:45: ingen gradvis zoom. Et kamera lenger ut, så han ser hele skipet, er nok.
- 26g: ved roret flytter `c_kmat` posisjonen m[12..14] = obj + (pos − obj)·faktor og legger til «over» i z, før motoren får matrisen. `c_krest` (krok 0x4404c7, `movq xmm0,[0xdd53ec]`, 8 byte) legger originalen tilbake rett etter. Spillets egne verdier (0xdd535c, 0xdd536c) ser derfor aldri endringen og kan ikke drive kameraet videre utover.
- skip.ini `[kamera] faktor=4 over=80`. faktor=1 og over=0 gir spillets eget kamera.
- Emulator: 278/278 PASS. Angres med `angre_runde26g.bat`.

## Runde 26h – hva musehjul-zoomen endrer (28.12)

- Spilltest 26g: å flytte matriseposisjonen før motoren fikk den, endret ingenting på skjermen. Flyttingen og tilbakekroken 0x4404c7 er fjernet.
- Rancor 19:59: finn hva som endrer seg når helten zoomer med musehjulet.
- 26h: `c_kmat` (matrisekroken 0x4404b5, bare lesing) noterer hver frame minste og største verdi til fots og ved roret av: zoommålet 0xdd8314 (musehjulet legges til ved 0x4e6e9c), glidet 0xdd82e8, fjæra 0xdd85c8 og avstand² mellom matriseposisjonen 0xdd53ec og objektet kameraet følger ([0xdd8348]+0x658).
- kamera.bin: mm ligger på byte 200 (2 moduser × 4 verdier × min/maks, float).
- skip.ini er tilbake til versjonen før 26g. Emulator: 272/272 PASS. Angres med `angre_runde26h.bat`.

## Runde 27 – helteskameraets zoom ved roret (28.12)

- 26h-loggen (761 frames): til fots fulgte glidet 0xdd82e8 og fjæra 0xdd85c8 zoommålet 0xdd8314 (30–49), og avstanden kamera–mål fulgte fjæra (34–58). BEVIST at det er musehjul-kjeden. Ved roret sto alle tre fast på 49, og avstanden (56–92) fulgte ikke.
- BEVIST (statisk): båtflagget [0xdd5328] leses i kamerafunksjonen bare ved 0x4e46a5. Med båtflagget setter 0x4e6d36 zoommålet til `[esp+0x48]`, og kameraet følger skipet løst (kappet av BoatZoomMax). Ellers bare 0x459927 leser flagget.
- 27: krok 0x4e46a5 (`mov eax,[0xdd5328]`) -> `bstub` -> `c_bflag`. Ved roret får kamerafunksjonen 0, så den bruker helteskameraet. Flagget selv endres ikke. Pil opp/ned endrer zoommålet 0xdd8314 med zoomfart (60/s), som musehjulet gjør til fots.
- skip.ini `[kamera] som_til_fots=1 zoomfart=60`. Emulator: 277/277 PASS. Angres med `angre_runde27.bat`.
- UKJENT: om helteskameraets grenser (30–ca. 50 til fots) kapper zoomen ved roret, og om høyden passer for skipet.

## Runde 28 – kamerasporet stoppet, rent bygg (28.12)

- Spilltest 27: piltastene flyttet zoommålet ved roret (28–63), men glidet 0xdd82e8 satt nesten hele tiden på 30 (maks 42,5). Det ga små, ujevne rykk innover. En grense til holder kameraet inne ved roret, utenom båtflagget. Ikke funnet.
- Rancor 20:36: stopp. 28 har ingen kamerakroker (0x4404b5 og 0x4e46a5 er spillets egne byte igjen) og ingen kameralogg (`kamera()` gjør ingenting). Kamerakode og -konstanter er kontrollert byte-like originalen. «Hold S» er fortsatt av. Kanonkuler, magasin-HUD og Shipwright er urørt.
- Kunnskap å bygge på senere: musehjul-kjeden 0xdd8314 -> 0xdd82e8 -> fjær 0xdd85b8 -> avstand (til fots). Båtflagget [0xdd5328] leses bare ved 0x4e46a5 (og 0x459927). Kameramatrisen går til motoren ved 0x4404b5–0x4404c2. Å flytte posisjonen der endret ikke bildet.
- Emulator: 270/270 PASS. Angres med `angre_runde28.bat`.

## Runde 29 – crew-kontrakter (28.12)

- Rancor 20:42: maks 12, skipet starter tomt, 30 % sjanse for at én mann dør per treff.
- Mannskapet bruker systemet som fantes: antallet ligger på skipet som attributtet RC_SKIP_MANN og følger lagringen. Ladetiden er 10 s med 0 mann og 4 s med 6 eller flere. Inntil 10 mann vises på dekk.
- `kontrakt(b)` ved roret (høyst én gang i sekundet): er det plass til 5 til (n + 5 ≤ maks) og ligger RC_CREW i inventaret, fjernes én kontrakt (`hero->0x6481b0(id, -1, 1)`) og n økes med 5.
- Treff fra fiendeskip på ditt skip (der skrog-HP trekkes): `rnd() < −0,4` (30 %) gir én mann mindre.
- `c_kuler`: 0 mann og RC_CREW finnes betyr ingen salve og tørt klikk. Uten vendor-pakka (ingen RC_CREW) gjelder ikke kravet.
- skip.ini `[mannskap] start=0 maks=12 kontrakt=5` (antall=12 er erstattet). Uten skip.ini er start 4, som før.
- Dataplass: den døde kameradiagnosen (kd) er fjernet, så dataene bruker 3816 av 4096 byte. Byggeskriptet viser nå gcc-feil direkte.
- Emulator: 274/274 PASS. Angres med `angre_runde29.bat`.

## Vendor9 – nye priser (28.12)

- Spilltest: butikken viste 30 100 for kulepakka (grunnpris 35 000) og 4 900 for kontrakten (grunnpris 5 000). Rancor: «helt sinnsyke», kontrakten kan godt koste 1000.
- Mål: kulepakka ca. 250, kontrakten ca. 1000. Viste priser delt på grunnpriser gir 0,86 og 0,98, så grunnprisene er satt til 290 og 1020 (ANTATT at forholdet holder også ved lave priser).
- `tools/vendor/prisjuster.py` bytter bare felt 30 i ZZ_RCVendor.par. Alle andre filer i pakka er byte-like. make_vendor.py er oppdatert med de samme prisene. Angres med `angre_vendor9.bat`.

## Runde 29b – av roret når skipet synker (28.12)

- Rancor 21:19: når skipet er ødelagt, kommer man ikke fra roret.
- BEVIST (statisk): spillets avstigning 0x52c7c0 starter med `jmp 0xf10100`, kant-sperra fra skip2. Den nekter avstigning når det ikke er land i nærheten, og klikker. Synkingen (`senkeget`) kalte 0x52c7c0, så sperra stoppet den på åpent hav. Det samme gjaldt avstigning for hånd.
- 29b: et sunket skip kaller `tvangav` (`push esi; mov esi,ecx; mov eax,[esi+0x24]; jmp 0x52c7c6`). Den gjør det kant-sperra gjør når den slipper gjennom, og går rett inn i spillets egen avstigning. Vanlig avstigning går fortsatt gjennom sperra.
- ANTATT: spillets egen avstigning (0x5287d0) setter helten i vannet når det ikke er land. UKJENT hvor han havner.
- Emulator: 274/274 PASS. Angres med `angre_runde29b.bat`.

## Runde 29c – fiendeskip flykter når du mister roret (28.12)

- Rancor 21:27: fiendeskip stopper med en gang helten mister roret, og bør heller flykte.
- Årsak: fiendestyringen `c_ai` kjøres bare fra ditt skip mens du styrer det (FAI-stubben). Uten deg ved roret fikk fiendene ingen ny fart og stoppet.
- 29c: `c_tick` for ditt skip kaller `c_ai` med `aflykt=1` når du ikke står ved roret (høyst hvert 150. ms). Da hopper `c_ai` over lyd, støt og nye fiender i nabosektor. Er du ikke ved roret, eller er skipet ditt sunket, og har fienden deg innen 3000, settes tilstand 3 (flykter): bort fra deg i 3/4 fart, uten å skyte. Utenfor 3000 patruljerer den som før.
- Emulator: 275/275 PASS. Fienden gikk i tilstand 3 og økte avstanden fra 630 til 984 på 6 s, uten salver. Angres med `angre_runde29c.bat`.

## Runde 29d – flyktende fiender synker ikke med deg (28.12)

- Rancor 21:35: de flykter, men synker også til bunns.
- Årsak: fiendenes flytehøyde `zref` er et glidende snitt av ditt skips høyde (D->pp[11]). Når ditt skip sank, fulgte fiendene med ned.
- 29d: `zref` oppdateres ikke når du er av roret (`aflykt`) eller skipet ditt er sunket. Fiendene holder den siste høyden.
- Emulator: 276/276 PASS. Ditt skip 300 ned ga zref uendret −126, og fienden ble liggende på −125. Angres med `angre_runde29d.bat`.

## Runde 29e – flyktede og sunkne skip fjernes (28.12)

- Rancor 21:41: flyktede skip må fjernes når de er langt unna, og ditt sunkne skip blir aldri fjernet.
- Fiender: et skip som har flyktet (`e->fly`, satt når det går i tilstand 3) fjernes med `fjern()` når du er utenfor rekkevidde (over 3000, eller ikke i samme eller nabosektor). Logg-kode 10.
- Ditt skip: `[skiphelse] fjern_sunket` (30) sekunder etter synkingen, på bunnen og uten helten om bord, fjernes det (`slippe` + `fobj_bort`). Logg-kode 11. own-lista holder fortsatt en referanse, så objektet frigjøres ikke under spillets kode. I runde 21b krasjet en tidligere fjerning (kall til NULL fra båtkoden 0x7abdc8). UKJENT om denne varianten unngår det. `fjern_sunket=0` slår det av.
- kontrakt og mannlagre er flyttet til .t2 (plass i .t3). Emulator: 278/278 PASS. Angres med `angre_runde29e.bat`.

## Runde 29f – eget skip fjernes ikke, fiender flykter videre (28.12)

- Spilltest 29e: krasj. `fiendeskip.bin` viser logg-kode 11 (ditt skip fjernet) som siste post, og `kanon_krasj.bin` viser c0000005 ved 0x7abdca med lesing fra 0x124. Det er samme sted som i 21b. BEVIST at fjerningen av ditt eget skip gir krasjen. Fjerningen bruker samme kall som for fiendene (`slippe` + `fobj_bort`), men spillets båtkode (0x7abd0c…, parkeringa 0xf10000/0xf11800) kjører videre på ditt skip etterpå. Hvorfor fiendeskip tåler det og ditt ikke gjør det, er UKJENT (ANTATT: helten/spillet husker «siste båt»).
- 29f: fjerningen er tatt bort. Ditt sunkne skip blir liggende på bunnen som før. `fjern_sunket` er ute av skip.ini.
- Rancor 21:56: de flyktende stoppet etter en stund. ANTATT årsak: ditt skip slutter å tikke når det er parkert på bunnen, og c_ai ble drevet derfra. 29f driver `c_ai(D->my.boat)` med aflykt fra hvilken som helst båts tikk når du ikke står ved roret på ditt skip.
- Emulator: 278/278 PASS. Angres med `angre_runde29f.bat`.

## Runde 30–31 – strøket (29.12)

- 30/30b: spillets frikamera (`cam.mode 1`) med sjekken 0x4dce60 satt til «nei», så styringen virket. Loggen viste at posisjon (0xdd83f0) og vinkel (0xdd82e0) ble satt, men bildet fulgte ikke.
- 31: kameraets omstart (0xdd8318 og 0xdd82b8, måler 0xdd83dc mot 0xdd535c og kapper med `BoatZoomMax`), slik Tab gjorde i runde 26. Virket heller ikke.
- Rancor 29.12: alle kamerabuilds strykes. Koden er tilbake på 29f.
