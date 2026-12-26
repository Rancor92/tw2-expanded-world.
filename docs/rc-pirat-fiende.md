# Pirat med muskett (26.12)

Pakke: `ZZ_RCPirat_1.wd` (`tools/pirat/make_pirat.py`). Krever ZZ_RCMusket.wd og ZZ_RCSkonnert_6.wd (modellene MANN_1-6).
Spawn: `Create RC_PIRAT_MUSKETT_01` (nivå 8, 1100 HP) eller `Create RC_PIRAT_MUSKETT_02` (nivå 40, 24140 HP). Ikke skriv tall bak navnet.

- BEVIST (kode/filer): klassefelt 23 er parti (`[klasse+0x54]`, lest i 0x51970b/0x51b741): 18 dyr, 19 monstre, 20 banditter, 21 vandøde, 25 nøytral. `BANDIT_BOW` er 25, derfor bygger piraten på `BANDIT_05_V` (20, bue, TM_WARRIOR).
- BEVIST: `Create` (0x74c4b0) leser navn og setter enheten foran helten.
- BEVIST: et .act med `baseFilename="HUMAN.act"` arver resten (spillets HUMAN_GUARD/HUMAN_F gjør det). `HUMAN_RC_MUSKET.act` bytter 32 tilstander, både Fight5 (bue) og Fight7 (armbrøst).
- BEVIST (regnet på skjelettet): musketten ligger langs +z i RightTool både i TW2s FIGHT7 og i RCs MUSKET_*. Ingen omregning trengs.
- RC-bevegelser: heve = MUSKET_SHOOT 0-11, sikte = MUSKET_TIGHTENED_1, skudd + lading = MUSKET_SHOOT_1_R 19-130 (3,7 s ved 30 bilder/s), gå/løp = N_MUSKET_WALK/RUN. Hvilestillingen er laget av bilde 0 i MUSKET_SHOOT_1_R + pust fra siktløkka, fordi RCs STRIKE2_IDLE_M ikke er hentet ut.
- chm-bein uten spor har fast `SelfMatrix`; `fk.py` leser den nå. Kanonkurven i runde 13 er regnet om: uendret.
- Våpenet er en egen klasse med skade 100, som fiendenes buer (spillerens muskett har 2200).
- ANTATT: motoren gir en NPC med armbrøstklasse våpenbevegelse 7. Ingen fiende i spillet har armbrøst. Blir det 5, brukes de samme bevegelsene.
- UKJENT til test: skade per skudd, om kula slippes nøyaktig på rekylbildet, avstanden han skyter fra.

## Krasj ved spawn (26.12 kl. 17:20), rettet i pirat2

- Krasjlogg: 0x7c26a5, hodevridning (SCALLERS) i animasjonsmikseren, tom tabell.
- BEVIST: spillet har faste lister over `textid` (0x7c7bee og 0x7c8ba1). Bare sett på lista får vridningstabellen `[sett+0x138]`. `ACT_SET_HUMAN_RC_MUSKET` sto ikke der, men fila hadde SCALLER-grupper. Kjørt gjennom spillets egen sjekk: gammelt navn avvist, `ACT_SET_HUMAN_GUARD` godtatt i begge lister.
- Flere filer kan ha samme `textid` (spillet gjør det selv, f.eks. FUNGUS_SPORE og HUMAN). Filnavnet er fortsatt `HUMAN_RC_MUSKET.act`.
- Bare `textid` er endret. `make_pirat.py` stopper på navn utenfor lista.
- Samme filelog viser at `ANI_KANONREKYL.chm` nå lastes mange ganger uten krasj (runde 13b).

## Skade (runde 14, 26.12)
Rancor: piraten «gir meg ekstremt lite damage. de må virkelig være en trussel».

**Lest ut (RPGCompute.eco er vanlig x86-kode, ikke bytekode):**
- Skuddskade fra fiende med bue-/armbrøsttype (skriptfunksjon 13, 0x1ccdd): `enhetens skade (felt 27) × våpenets skade / 100 × (100+tillegg) × 3 / 400`, så vanskelighetsgrad ×0,5 / ×1 / ×1,5 (0x1bfd0).
  At faktorene er felt 27 og 56/57 er sluttet av plasseringen, importnavnene er ikke oppløst. Pirat 01 fikk da 36 × 100 % × 0,75 = 27 før rustning, pirat 02 603.
- Treff (skriptfunksjon 40, 0x1e891): summen av `skade × (100 − vern %) / 100` per skadetype, vern stoppes ved 100.
- Spillet kaller den fra 0x525a88 → 0x5d6670(angrep, mål, …, &skade, …). Skytteren er [ebp+0x10], fra missil+0x19c.

**Endret:** kroken på 0x525a88 (`c_pirat` i fiende.c) kjører skriptet som før. Er målet helten, skytteren RC_PIRAT_MUSKETT_01/02 og svaret over 0,
holdes skaden innenfor 25–40 % av full helse (01) eller 40–55 % (02). skip.ini `[pirat]` min / maks / elite. Følger ikke vanskelighetsgraden.
Felt 27 for pirat 01: 36 → 400 (gjelder andre mål enn helten). De 12 siste treffene logges i `RCMusket\pirat.bin` ('PIRT', antall, så 5 tall per treff: nr, pirat, full helse, spillets skade, ny skade).
Prøvd bare i emulering (192/192), ikke i spillet. Gjelder bare Skonnert-exe-en.
