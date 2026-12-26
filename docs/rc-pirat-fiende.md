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
