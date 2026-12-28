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
- `Create RC_SHIP_VENDOR` lager en handler («Ship Chandler», navnet skal byttes).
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

## Neste

1. Test handleren med 24h. Hvis varene ikke vises, prøv pristyper ≤ 90 (65–68 eller 71–75 selges av få butikktyper) i stedet for 91 og 92.
2. Nytt navn på handleren.
3. Kanonkuler: 3 per side per bredside trekkes fra inventaret, og du kan ikke skyte uten.
4. Mannskapskontrakter blir mannskap om bord. Mannskap kan dø i kamp, og senere forlate skipet uten rations, som i RC.
5. Hjelpefilene `test_uten_mods.bat` og `legg_mods_tilbake.bat` ligger i spillmappa (`tools/bisect/`).
