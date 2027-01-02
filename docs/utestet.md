# Utestet i spillet (oppdateres hver runde; Rancor spør om «utestet liste»)

Sist oppdatert 30.12 23.28. Alt under er installert, men ikke prøvd i spillet.

| Runde | Hva | Hvordan teste |
|---|---|---|
| plass1 | Ting havner ikke lenger oppå forhåndsvisningen (ny forhåndsvisning / ekte ting lages runden etter at den gamle er fjernet) | Plasser flere ting på samme sted, også person og tønne |
| kat2 | Kategoriene «Lights and fire» (54), «Physics objects» (47), «Traps» (31) | Bla med Numpad * og /, sett ut bål/fakkel/lampe (lyser?), gå over en felle (utløses?) |
| fiender1 | «Enemies: Pirates/Necris/Scapulari», Numpad 9/3 = nivå 1–60 for fiender, Numpad 5 lager valgt nivå | Sett ut fiender på ulike nivå; fiendtlige? riktig nivå? piratene ser riktige ut? |
| fiender1 | [plassering] kategorier= gjenopprettet i skip.ini (var fjernet av kat2) | Plasseringsmodus virker og kategoriene kan blas |
| sabel1 | «Pirate (saber)»: sabel etter nivå, uten skjold | Holder sabel, angriper |
| bake2 | Bakeverktøyets [fjern] i nytt spill / eldre save (de 10 fjernede tingene + F2 ut av [fast]) | Nytt spill eller gammel save, gå til stranda |
| work1 | Dumpen ved fjerning og Numpad 7/9/1-eksperimentet ligger fortsatt i exe-en (ufarlig) | – |
| fjern3 | Navn i fjernemodus virker ikke (viser «object <id>») – kjent feil, ikke rettet | – |
- lenke3: Numpad 7 i fjernemodus lenker en person (lenke2 testet: holdes på plass, men gikk på stedet). lenke3 tømmer gangruten hver runde.
- plass4: personer og fiender skal ikke lenger lande oppå forhåndsvisningen; muskettpiratene i Enemies: Pirates.
- musk4: Pirate (musket) og Pirate archer som ekte banditter (musk3 testet: muskett OK, men sivil og ropte HELP).
- gud1: udødelig i plasseringsmodus; Home/End = sprintfart.
- laste1: TESTET, virket ikke (BkgSlideShow er ikke lasteskjermen). Kan angres.
- mann2: 12 piratmodeller i stedet for 6 (katalogpirater og muskettpirater).
- flint1: Pirate (flintlock) i Enemies: Pirates med nivåvalg.
- vill1: Pirate villager i People: Pirates (nøytral, slår tilbake).
- flint2: flintlåspiraten lader om med RCs omladingsanimasjon mellom skuddene.
- bombe2: Pirate (bomber) i Enemies: Pirates (RC-kast og RC-granat, eksploderer som TW2s bombefelle).
- bombe3/rek1: bomben sprenger ikke ved spawn; kast og bombe i takt; kameraet hopper ikke ved treff fra muskett-, flintlås- og bombepirater.
- potff2: én verden i PotFF-kampanjen (hovedspill + PotFF), start i Vakhmaar via PotFF-menyen med importert helt.
- potff3: som potff2, men PotFF-dialogenes gester (bevegelser under samtaler) peker nå på riktige dialoger.
- potff3: TESTET, krasjet ved ny PotFF-kampanje rett etter questfilen. diag1 (bare PotFF-quester): TESTET, ingen krasj, men ingen Dar Pha.
- potff4: sammenslåtte quester + hovedkampanjens kartskript (Dar Pha, vakter, mellomsekvenser i Vakhmaar).
- potff4: TESTET, krasjet. diag2 (bare hovedspillet): TESTET, virker (Dar Pha, ut av slottet). diag3: TESTET, krasjet.
- potff5: questfila i riktig bolk-rekkefølge (NPC-er før quester).
- potff5: TESTET, starter uten krasj i Vakhmaar.
- diag4: start på PotFF-øya (12_A01) i den sammenslåtte verdenen.
- diag4: TESTET, virker (PotFF-start med mellomsekvens, hele kartet synlig).
- potff6: teleporten Kanger Bay åpen fra start; første ankomst dit sender helten til PotFF-innledningen på 12_A1.
- potff6: TESTET, virker.
- sl1: Saint Lucia (gruppe 30) på kartet, bare byruta som terreng + tavernaen med møbler, lys og dører.

- dyr1: RC-lyder på papegøye og krabber. `Create RC_PARROT`, `Create RC_CRAB_01`, `Create RC_CRAB_02`. Angre: RCMusket_backup\dyr1_inst\angre_dyr1.bat.

- sl2 (diagnose): `jump 30_A01` og `jump 13_A01`. Angre: RCMusket_backup\sl2_inst\angre_sl2.bat.
- sl3 (diagnose): `jump 13_A01` og `jump 30_A01`. Angre: RCMusket_backup\sl3_inst\angre_sl3.bat.
