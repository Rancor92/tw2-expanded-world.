# Status – skip, kamp og handler (oppdatert 28.12.2026)

Kort oversikt over hva som er installert og virker. Detaljer per runde står i
`rc-fiendeskip-kartlegging.md` (skip, kamp, HUD) og `rc-vendor-kartlegging.md` (handler).
BEVIST = testet i spillet eller bevist i koden. ANTATT = ikke bekreftet.

## Installert nå

| Fil | Versjon |
|---|---|
| `TwoWorlds2_RCMusket_Skonnert.exe` | runde 24h (`tools/exe_chain/make_fiende17.py`, kilde `fiende.c`) |
| `RCMusket\skip.ini` | runde 24 (har `[handel]`, `[kamp]`, `[skiphelse]`, `[sprut]`, `[hud]`, `[kamera]`, `[fiendeskip]`, `[mannskap]`) |
| `WDFiles\Mods\ZZ_RCSkonnert_1.wd` | 16b (skip, lanterner, sprut, skadelag) |
| `WDFiles\Mods\ZZ_RCVendor_1.wd` | v2 (`tools/vendor/make_vendor.py`): handler, kanonkule, mannskapskontrakt, butikktype 50 |

Hver runde har en `angre_rundeNN.bat` i spillmappa. Den flytter de nye filene til
`RCMusket_backup\Skonnert_rundeNN` og legger tilbake forrige runde fra `..._inst`. Ingenting slettes.

## Lagt til 27.–28.12

### Fiendeskip
- Når du seiler inn i en ny sektor, kan et fiendeskip dukke opp i en nabosektor (ikke bak deg), høyst 3 samtidig. BEVIST.
- Sunkne fiendeskip fjernes etter 20 sekunder. `[fiendeskip]` i `skip.ini` styrer sjanse, maks, pause, fjerning og minsteavstand.

### Ditt skip
- Skipet ditt synker når skroget har 0 i helse. BEVIST.
  - Helten tas fra roret, og skipet går til bunns. Det fjernes aldri, fordi det krasjet spillet.
  - Mannskapet fjernes når skipet går ned. Ikke testet i spillet.
- Helten kan dø om bord.
- Du kan ikke gå fra roret mens du er i skipskamp, det vil si mens et fiendeskip har deg som mål eller du er truffet de siste 8 sekundene (`[kamp]`). Da hører du et tørt klikk. Ikke testet i spillet.
- Skaden ses på skipet (hull, brann, røyk). Helsekula viser alltid heltens helse.

### HUD, kamera og effekter
- Hestens fartsstolpe viser kanonvinkelen når du står ved roret. BEVIST. Musehjulet setter vinkelen.
- Pil opp og ned zoomer kameraet ved roret (`[kamera]`).
- Vannsprut fra RC rundt skroget når du har fart (`[sprut] intervall`, 500 ms). BEVIST.
- Lanternene lyser med oransje glass. BEVIST.
- RCs egen HUD (bredsidehjulet) ble prøvd og tatt bort.

### Handler (påbegynt)
- `Create RC_SHIP_VENDOR` lager en handler («Shipwright»).
  - Han får butikk med butikktype 50, og kanonkuler og mannskapskontrakter legges inn.
  - Han merkes som samtaleenhet. Space mens han er i siktet åpner handelsvinduet.
- BEVIST: handelsvinduet åpnes og kan lukkes. Butikken fikk varer i 24g, men bare attributtkrystaller.
- UKJENT: om kanonkuler og kontrakter vises med 24h.
- Ikke gjort: kulene brukes ikke ved skudd, kontraktene blir ikke mannskap, og rations finnes ikke ennå.
- Hvordan butikkene i TW2 virker:
  - Butikktypen (første tall til `0x8af360`) peker på `SP_*`-poster i par-fila. SP-felt: 1 = butikktype, 2 = pristype, 3 = prosent av prisen, 4 = ukjent, 5–6 = min og maks antall.
  - Gjenstandens pristype står i felt 27 (gjenstander med 52 felt), eller felt 29 (våpen og klær).
  - `PRICETYPE1` (pristype 37) gir attributtkrystaller, trolig i alle butikker.

## Kjente problemer

- **LOD-fiksen krasjer Bayan.** `parameters\AutoexecGame2.con` med loadlevelmargin 3000 / unloadlevelmargin 4000 gir gjentatt lasting og krasj i Bayan. Det skjer også i vanlig TW2 uten mods (BEVIST 28.12). Fila ligger nå i `RCMusket_backup\lod_fiks\`. Prøv lavere tall hvis den skal tilbake.
- De gamle testpakkene for RC-øya ligger fortsatt i Mods: `ZZ_RCIsland_test*.wd` og `ZZ_RCIsland_7_PHXFIX_test.wd`.
- Krasjloggen skrives til `RCMusket\kanon_krasj.bin`.

## Arbeidsliste 28.12

1. **Tester som mangler fra 27.12** (skip: `Create RC_SKONNERT_01`)
   - [x] Handleren selger Cannonball og Crew Contract med RC-ikoner (24n). Løsningen var innholdsflagg 1 i par-fila.
   - [ ] Runde 22: fjernes mannskapet når ditt skip synker?
   - [ ] Runde 23: hindres du i å gå fra roret i skipskamp, med tørt klikk?
2. **Handleren ferdig**
   - [x] Navn: «Shipwright» (24o).
   - [ ] Vises ikke varene: bytt til pristyper ≤ 90 (65–68 eller 71–75) i stedet for 91 og 92.
3. **Kanonkuler brukes**
   - [ ] 3 kuler per side per bredside trekkes fra inventaret. Uten kuler kan du ikke skyte, og du hører et tørt klikk.
4. **Mannskapskontrakter blir mannskap**
   - [ ] Kontraktene i inventaret blir mannskap om bord når du tar roret.
   - [ ] Mannskap kan dø når skipet blir truffet.
   - Senere: rations, og at mannskap forlater skipet uten mat, som i RC.
5. **World Merge og editoren**
   - [ ] Tilgang til mappa `tw shit` på skrivebordet (Claude-appen: + → Add folder). Se hvordan quester og steder er laget.
   - [ ] Sjekk om `Editor.wd` hører til en editor vi kan bruke. `campaign_mod.WD` (Sedatistans kart) viser formatet: `Levels\Config\*.txt`, `.lnd` og `Quests\*.qtx/.dat/.lan`, der `.qtx` er en quest-tekst med QUEST/NPC/GIVER/FC/ACTION.
6. **Opprydding**
   - [ ] Flytt `ZZ_RCIsland_test*.wd` og `ZZ_RCIsland_7_PHXFIX_test.wd` ut av Mods, med en angre-fil.
   - [ ] Eventuelt LOD-fiksen tilbake med lavere tall.

## Senere

- Skipsreparatør (Rancor 28.12 22:06): ditt sunkne skip blir liggende på bunnen. En egen figur ved en dokk tar 5000 gull. Da flyttes det samme skipet (ikke et nytt) fra bunnen til dokken han står ved, med full helse. Spillet beholder dermed skipet helten husker.

- Krasj ved avslutning og «borte» lagringer (28.12): skyldtes at Steam ikke var innlogget. Spillet brukte da den tomme profilen `default` i stedet for `default1` og fant ikke lagringene. Når Rancor logget inn igjen, var alt i orden. Ikke modden.

- Zoom ved roret (stoppet 28.12 etter runde 26–27; se rc-vendor-kartlegging.md, «Runde 28»). Neste spor er grensen som holder glidet 0xdd82e8 på 30 ved roret.

- Små ikoner i inventaret (oppdaget 28.12, trolig der før vendor-arbeidet). Ikke vendor-pakka og ikke exe-en (testet: like små uten ZZ_RCVendor_1.wd og med original TwoWorlds2_DX10.exe). Ingen endrede filer i WDFiles/parameters. Gjenstår: spillets innstillinger utenfor spillmappa, oppløsning eller Windows-skalering. Lagt til side etter Rancors ønske.

- Faste steder og props i uferdige områder, så nye quester (`.qtx`) og en fast handler i en havn med ekte dialog.
- Raven's Cry: open world med fri seiling mellom øyene. Krasjfiksen for RC: `docs/rc-krasjfiks.md`.
