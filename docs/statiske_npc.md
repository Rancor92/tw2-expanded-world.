# Statiske handlere/NPC-er – funn så langt (30.12, satt på vent)

Mål (Rancor): plasserte handlere/NPC-er skal stå i ro ved boden, som i grunnspillet. Ikke løst.

## Prøvd, virket ikke
- `ec.SetIsScriptCommandTarget 1` (setter bit 0x8000000 i [enhet+8], 0x73f0d0 -> 0x8afa30 -> 0x517920).
- `ec.SuspendUnit` (0x749ea0 -> 0x8aea20 -> 0x512270, bit i [enhet+0xf0]).
- Ordre i hjernens kø (stay1): 0x8fb800 krever [hjerne+0x64] & 8; både fast handler og vandrende NPC har 0x620004 -> «takes no orders».
- Endre MobBrain-verdier (stay2): +0x3c=0, +0xb0=1, +0x88/+0x94=0 og mål = egen posisjon. Ingen virkning.

## Funn
- Arbeidssystemet: `Parameters\work_config.xml` (22 grupper, 150 arbeid). Handlere har arbeidet «Selling» (MESH NODE_SELL.vdf, WORK_TIME 3–21,
  RADIUS 3, SHOP_TYPE). Parser 0x55d5c0 (arbeid+0x20 = node-modellnavn), gruppe 0x55df30. Nodene er ikke par-klasser; kampanjekartene (.lnd)
  er ikke lesbare her (ikke zlib).
- workdump (fast handler id 2246 på 2687,2542 mot vandrende Shipwright id 20157): ingen arbeidspunkt-objekt i sektorens rutenett nær handleren.
- RTTI virker: vtabell-4 -> CompleteObjectLocator -> TypeDescriptor (+8 = navn). Enhet = CUnit (0xc9106c), hjerne [enhet+0x3f4] = AI::MobBrain (0xc99eec)
  for begge.
- NpcBrain-oppførsler i exe: NpcStayBehaviour (vt 0xcb4564, lages i 0x8fb9d3 under hjernebygging), WanderBehaviour (0xcb53a4), PrivateWorkBehaviour
  (0xcb86a8/0xcb8654), WalkOnGraphBehaviour (0xcb3e84), NodeWalkerSuspend, WorkStateManager, CWorker/CWorkSlot.
- Kartets ordre til enheter: 0x58d650 (ordreliste +0x78/+0x7c, 0x28 byte per ordre): type 0 gå til (0x56cc30/0x56cc80), 1 følg, 2 posisjon/retning
  (0x56ccd0/0x56cd20), 3 {3,3,verdi}; allokator 0xa59e50(størrelse, 0x264, 0xc7e7b0).
- `AttachCustomWork "%s %s %s"` (0x7411e0 -> 0x526a70 -> 0x524760) gjelder gjenstander i hendene, ikke plassering.
- Klassenavn fra id: navnetabellen 0xd71110 (bøtter +4, antall +8, node neste +0, navn +8, id +0xc) – fjernemodusens navneoppslag virker likevel ikke
  i spillet (viser «object <id>»); workdump.bin tag 5/6/7 har et utdrag av tabellen til feilsøking (ikke analysert).

## Mulige spor senere
1. Hvordan en enhet får et arbeid (CWorker/WorkStateManager/PrivateWorkBehaviour): finn hvem som lager PrivateWorkBehaviour (0x945a65) og hva den leser.
2. Hvorfor handleren i grunnspillet har en NpcBrain-kjede (behaviour-objekter ved +0xf70…) – sjekk om de hører til enheten eller naboobjektet
   (dumpen leste 0x1400 byte; CUnit er trolig ~0xa10 byte).
3. Nødløsning: flytt plasserte NPC-er tilbake til hjemmepunktet når de har gått mer enn et par meter.

## I exe-en nå (stay2-bygget, sha 2dbf3be2…)
- Fjernemodus: Numpad - fjerner (med navn hvis oppslaget virker), alt som fjernes dumpes til RCMusket\workdump.bin, Numpad + dumper uten å fjerne,
  Numpad 7/9/1 = stay2-eksperimentet (ufarlig, gjør ingenting synlig). Angre til bake2-exe: RCMusket_backup\work1_inst\angre_work1.bat.
