# Oppskrift: et RC-skip som styrbart skip i TW2 (26.12.2026)

Dette er en samlet oppskrift for å lage et nytt skip, for eksempel en annen RC-skipstype, med det vi lærte på skonnerten
(`RC_SKONNERT_01`). Detaljene og bevisene står i de andre dokumentene. Her står rekkefølgen, skriptene, hva som er spesielt for
skonnerten og feilene vi ikke skal gjøre på nytt.

Merking: **BEVIST** = lest i fil/exe eller sett i spillet. **ANTATT** = sannsynlig, ikke kontrollert. **UKJENT** = ikke undersøkt.

Kontroll 26.12: `build_var.py … skonnert` og `make_skade.py` er kjørt på nytt fra arbeidsområdet. De ga `ZZ_RCSkonnert_1.wd` og
`_4.wd` med nøyaktig samme filer og innhold som det som er installert (wd-hashen endres alltid, fordi `wd.pack` legger inn klokkeslettet).

## 1. Hva skipet består av når det er ferdig

| Fil på PC-en | Lages av | Innhold |
|---|---|---|
| `WDFiles\Mods\ZZ_RCSkonnert_1.wd` | `tools/rc_ship/fase2d_kjor/build_var.py <rc_ship_2a> <ut> skonnert` | klassen (`ZZ_RCSkonnert.par`), modell `.chv`, fysikk `.phs`, effekt-/lyd-/missilklasser, RC-partikler, 5 teksturer |
| `ZZ_RCSkonnert_2.wd`, `_3.wd` | `fase2d_kjor/lag_skonnertpakke.py` | resten av teksturene (kontrollerer at alle navn modellen bruker finnes) |
| `ZZ_RCSkonnert_4.wd` | `skip_skade/make_skade.py <skiprc> <ut.wd>` | RCs skadelag per skrogsone og nivå (`EQ\RC_SKADE\SKADE_<sone><nivå>.vdf`) |
| `ZZ_RCSkonnert_5.wd` | `mannskap/make_ror.py <ZZ_RCMusket.wd> <RCs HERO.act> <ANI_CREW_WHEEL.chm> <ut.wd>` | rormannens tilstander i hero.smt/HERO.act + flyttet `ANI_CREW_WHEEL.chm` |
| `ZZ_RCSkonnert_6.wd` | `mannskap/make_mannskap.py <mannrc> <ut>`, så `mannskap/make_kanon.py <wd_6> <CANNON_01.vdf> <wd_1 med kanoner> <ut>` | 6 mannskapsfigurer, deres animasjoner, `KANON.chv` + `ANI_KANONREKYL.chm` |
| `TwoWorlds2_RCMusket_Skonnert.exe` | `tools/exe_chain/make_fiende13.py` (se §4) | styring, kanoner, fiender, helse, mannskap, lyd, rormann, sektorkant-sperre, havtabell |
| `RCMusket\skip.ini` | for hånd | tall som kan justeres uten ny exe |
| `RCMusket\skiplyd.bin` | `skip_lyd/make_skiplyd.py <skiprc> <ut>` | RCs skipslyder for mikseren i exe-en |

Skipet lages i spillet med konsollkommandoen `Create RC_SKONNERT_01` (uten tall etter navnet).

## 2. Inndata (ligger ikke i repoet)

Arbeidsområdet i `/home/claude` holder i høyst 30 dager. Mappene under må lages på nytt med uttrekksskriptene hvis de er borte.
Skriptene kjøres av Rancor i Windows PowerShell 5.1, leser bare, skriver bare til en ny staging-mappe og stopper hvis noe ikke stemmer.

| Mappe | Hva | Hentes med |
|---|---|---|
| `/home/claude/rc_ship_2a` | RC-skipsdelene (vdf/mtr), konvertert (`conv/`, `cand_seil/`), TW2-båten (`u/tw2/...`), `tex_kjorbar_1.wd` | `fase2a/hent_skonnert_2a.*`, `fase2b_tex/hent_teksturer_2b.*`, konvertering `fase2a/convert_2a.py` |
| `/home/claude/rc/x_physic`, `x_startup`, `x_update0` | RCs kollisjon (`Physic/SHIPS`), `Parameters/Ships/*.cfg`, `Main.par` | utpakking av RC-arkivene physic/startup/update0 (samme metode som øya) |
| `/home/claude/x/all_Physx` | TW2s `.phs`-filer (malen `EQ_BOAT_01.phs`) | utpakking av TW2 Physx-arkivet |
| `/home/claude/wm/x_ASTER_MALE_1.` | TW2s `TwoWorlds.par` og `TwoWorldsDLC_PotFF.par` (malen `EQ_BOAT_01`) | WorldMerge-uttrekket |
| `/home/claude/skiprc` | skadelag, brann/røyk-partikler, lyd | `rc_ship/skip_rc/hent_skip_rc.*` |
| `/home/claude/kanonrc` | kanonpartikler og -teksturer | `rc_ship/kanon_rc/hent_kanon_rc.*` |
| `/home/claude/mannrc` | mannskapsfigurer, rormann og mannskapsanimasjoner | `rc_ship/mannskap/hent_mannskap_rc.*`, `hent_mannskap2_rc.*` |

For en ny skipstype må manifestene lages på nytt for den typens filer (`make_manifest_2a.py`, `make_manifest_tex_2b.py`,
`make_manifest_skip.py`, `make_manifest_kanon.py` leser RCs innholdsfortegnelse og cfg). De er i dag skrevet for `SHIP_01` / `Ship_11_2.cfg`.

## 3. Oppskriften, steg for steg

Hvert steg har en kontroll som må bestå før neste. Ingen spilltest før steg 9.

1. **Velg skip og riggnivå.** Klasse i RCs `Main.par` → modell (`SHIPS\SHIP_nn\SHIP_nn.vdf`) og cfg (felt 2 og 36; tabell i
   `tools/rc_ship/rc_ship_classes.tsv`). Del-listen per nivå lages som `schooner_parts_by_level.tsv` (fase 1 §1.2, fase 2b §4).
2. **Hent filene** (§2). Kontroll: hashene i `resultat_*.tsv` mot manifestet (`verify_2a.py`, `verify_tex_2b.py`).
3. **Konverter modellene** (`convert_2a.py`): fmt 2 (44 B, tredje UV) → fmt 1 (36 B); shadere TW2 ikke har byttes
   (`lightmap_sss`→`lightmap`, `Chrome_window/glass`→`chrome`), så `_hs`-utgavene i `build_var.py` (`HS`). Seilplass 1 får TW2s
   `Eq_boat_sail_bump.dds` (`cand_sails_2a.py`). Kontroll: alle tegnbare noder fmt 1, alle shadere finnes i TW2 (fase 2b §14).
4. **Sett sammen delene** fra cfg: `world = t + R·s·A(p)`, `A(x,y,z) = (−x, z, y)`, `R = Rz(−rx)·Rx(ry)·Ry(−rz)`, forelderkjeden først
   (`assemble_2a.py`, `frame()` i `build_var.py`). Kontroll: tre ortografiske bilder, mål mot RC-boksene, vantene treffer benkene.
5. **Velg origo O.** Helten settes hver frame i båtens matrise + lokal **(−3, −26, +5)** (BEVIST, globale konstanter, skal ikke endres).
   Mål ståplassen H bak rattet på dekk og sett **O = H − (−3, −26, 5)**. Skonnert: H = (−1,4; −178; 33,5), O = (1,6; −152; 28,5).
   Rorets kraft virker hardkodet i lokal (0, −40, 0) (BEVIST), altså 40 akter for O. Kontroll: dekk under H, ingenting over hodet.
6. **Bygg `.phs`** (fysikk) med `phsfile.py` fra TW2-båtens mal:
   - RCs skrogbokser fra `SHIP_nn_k.phx` (lokal = SelfMatrix·ParentMatrix⁻¹, halvmål = barnets TMax; RC-kapsler har skala i matrisen,
     r = Sx/2, h = Sy), regnet om med A og flyttet til O.
   - Dekksutstyr som tynne skallplater (4 sider + topp, halv tykkelse 0,1), ikke massive bokser rundt utgangspunktet (`SKALL_SEL`, `EXITP`).
   - Masse = TW2-båtens 250 × volumforholdet. Flytepunkter: 2 stk., z = −O_z (vannlinja = cfg z 0), plassert i TW2-båtens proporsjoner
     (fase 2b §8.2–8.3). Vannlinja bestemmes bare av flytepunktenes z, ikke av masse eller volum (ANTATT ut fra koden, stemmer i spillet).
   - Kontroll: rundtur byte-lik, ingen former for seil/tau/flagg, alle former innenfor det synlige skroget, strålesøk over dekket uten hull
     (`check_skall.py`, `check_vegg.py`).
7. **Bygg `.chv`** (modell): alle deler bakt inn i én modell, skinnet til beinet `Hull`, med TW2-båtens `ANI_EQ_BOAT_01.chm`.
   **Ingen Box-noder** (se §5.1). Kontroll: modellens mål = formenes mål ± margin, alle teksturnavn finnes (`lag_skonnertpakke.py`).
8. **Klassen** (`.par`): klon av `EQ_BOAT_01` der bare modellfeltet (felt 2) er nytt, eget GUID, egen `--NULL--ext…`. Effekt-, lyd- og
   missilklasser klones på samme måte (`klon()` i `build_var.py`). Kontroll: `parfmt.build(parse_full(p)) == p`, alle referanser finnes.
9. **Exe** (§4) og **første spilltest**: `Create <KLASSE>` ute på vannet. Sjekk: modell, flyting, ombord, styring, ut av styringen på dekk.

## 4. Exe-kjeden for skip

Rekkefølgen (hver fil sjekker hashen på inngangsfila): `make_exit40.py` → `make_parkfrys.py` → `make_kant.py`/`make_kant2.py` →
`make_skip.py` (skip, skip2, skip3) → `make_kanon*.py` → `make_fiende*.py`. Siste runde bygges i én kjøring:

```
SKIPLYD=/mnt/user-data/outputs/runde4/skiplyd.bin python3 tools/exe_chain/make_fiende13.py \
    /mnt/user-data/outputs/kanon/TwoWorlds2_RCMusket_Skonnert_foer_kanon.exe <ut.exe>
```

All logikk for fiender, helse, mannskap, kanoner på dekk, lyd og rormann ligger i C (`fiende.c`, fast adresse 0xf16000, data 0xf3c000).
Byggeskriptet emulerer exe-en og stopper ved første FAIL (runde 14: 192/192). Ny runde: frys `fiende.c` som `fiendeNN.c` for den forrige
byggefila, og lag en ny `make_fiendeNN.py`.

Et skip regnes som RC-skip når aktøren har **minst 100 former** (`shapes(a)>=100` i `c_tick`, `cmp eax,100` i PARK-vakten og
fartskroken). TW2-båten har 19. Et nytt skip med ≥ 100 former får altså all skonnertlogikk, også skonnertens tall i §6.

## 5. Feller vi gikk i (ikke gjør dem igjen)

1. **Box-noder i `.chv` skjuler havet og stenger utgangen** (BEVIST i spillet, fase 2b §25–27). De 28 store skrogboksene ga et hull i havet
   og hindret helten i å gå ut. Kollisjon hører hjemme i `.phs`.
2. **Utgangspunktet:** spillet setter helten 50 bak seg (0x528816). På et langt skip havner han i sjøen. `make_exit40.py` gjør det til
   40 fram (gjelder alle båter). BEVIST.
3. **Sektorgrenser:** koordinatene er per sektor (5120). Går helten av over en grense, faller han i vannet. `make_kant.py` sperrer
   avstigning når en form er under 30 fra en kant. BEVIST. Alt som regner avstand eller lager kuler må bruke skipets sektor og regne om
   (0x56e400), ellers havner kulene ~5000 feil (fiende runde 1–1c).
4. **Fysikken sover langt unna:** aktivt område er [0xdd4888] = 800 (BEVIST); exe-en hever det til `aktiv_radius` (2400). Kuler som
   flyr ut av området fjernes stille med mindre exe-en beholder dem (kanoner runde 6).
5. **Frys:** skipet fryses ved førerbytte. Uten fører holdes det frosset (PARK), ellers ble helten drept av dekket i bevegelse.
6. **Havtabellen:** TW2s merketabell for havbiter (0xe42480, 0x2000 plasser) renner over med stor synsvidde, gir hull i havet og
   overskriver grafikkpekere (krasj 0xb1cfdb). Flyttet til 0xf1c000 med 0x20000 plasser. Feilen er i originalspillet. BEVIST.
7. **Animasjoner (.chm):** et beins underbein må ha nummer 0..ChildCount−1. Fjernes bein, må tallet rettes, ellers krasjer lasteren
   (0xb964d0) når modellen lastes. Emuleringen laster ikke modeller og fanger det ikke. `make_kanon.py` har kontrollen `beinfeil`.
8. **Handlingssett (.act) med SCALLER-grupper** må ha en `textid` fra spillets faste liste (0x7c7bee), ellers krasj 0x7c26a5.
9. **Heltens tilstandsmaskin** er `helt+0x3f8` (ikke +0x360). Byggeskriptet leser den ut av spillets egen instruksjon.
10. **Overlapp i kode/data-områder:** én loggbuffer over krokkoden ga krasj (kanoner diagnose 2). Byggeskriptet sjekker nå at ingen
    områder overlapper.
11. **Festede effekter** (skadelag, brann) må flyttes rett etter skipet hver tikk (`folg()`), ellers flimrer de i fart.

## 6. Alt som er målt for skonnerten (må måles på nytt for et annet skip)

| Hva | Hvor | Skonnertens verdi |
|---|---|---|
| Origo O | `build_var.py:41`, `make_skade.py:9`, `make_fiende13.py:88` (`OO`) og `:1695`, `make_kanon.py` (via modellen) | (1,6; −152; 28,5) i cfg |
| Utgangspunkt på dekk | `build_var.py:66` `EXITP` | (−1,4; −138; 33,5) |
| Props med skallkollisjon, deler som fjernes, deler som flyttes | `build_var.py:62` `SKALL_SEL`, `:63` `FJERN`, `:73` `FLYTT` | navn og id fra `Ship_11_2.cfg` |
| Vantkorreksjon | `fase2d_kjor/vant_korr.json` (`vant_fit.py`) | 2 vantsett |
| Kanonene | `build_var.py` (4 ekstra `CANNON_01`), `make_fiende13.py:89` `MUZ` (munninger), `fiende.c:290` `PL[0..5]` | 3 per side |
| Mannskapets plasser | `fiende.c:290` `PL[6..9]` (fra cfg `CREW_*`) | 10 plasser |
| Treffbokser for kuler | `make_fiende13.py:71` `BOXES` (.phs-ramme) | skrog, master, råseil |
| Skrogsoner for skade (baug/midt/akter) | `fiende.c:460` og `:560` (y > 174, > 82) | 6 soner, samme deling som `SHIP_01_1..6` |
| Grunnstøtingspunkter | `fiende.c:443` `kpt` | 6 punkter langs kjølen, z −55 |
| Brann- og røykpunkter | `fiende.c:219` `bp` | 4 punkter |
| Skipets midtpunkt for avstand/AI | `fiende.c:486`, `:497–498`, `:579` (`lok(…,0,125,…)`) | lokal y 125 |
| Vannlinje under kulene | `fiende.c:437` og `KV['WL']` | 28,5 = O_z |
| «Nær skipet» for rormannen | `fiende.c:371` (360000 = 600²) | 600 |
| Rormannens plass | `make_ror.py:41` `flytt()` | (1,6; 6,0; −23,3), målt på to skjermbilder (`maal_rormann2.py`) |
| Skadelagenes kilde | `make_skade.py` (`SHIP_01_<sone>_D<nivå>.vdf`) | 6 soner × 3 nivåer |

Tallene ligger i dag fast i koden. Skal to skipstyper finnes samtidig, må exe-en kjenne igjen typen (for eksempel på antall former eller
klasse-id) og velge sitt sett. Det er ikke laget (UKJENT hvordan best).

## 7. De andre RC-skipene (målt 26.12 fra RCs kollisjon og cfg)

Mål i cfg-rammen (x tvers, y forover, z opp), fra skrogboksene i `Physic/SHIPS/SHIP_nn/SHIP_nn_k.phx`. «Dekksplater» = bokser der den
loddrette halvtykkelsen er under 5.

| Modell | Brukes av (eksempler) | Seksjoner | Bokser | Dekksplater | x | y | z |
|---|---|---|---|---|---|---|---|
| SHIP_01 | skonnertene (`Ship_11_2`, `Ship_12_2`) | 6 | 28 | 14 | −53…52 | −201…150 | −8…45 |
| SHIP_02 | liten galeon (`Ship_21`) | 8 | 128 | 53 | −70…70 | −202…251 | −43…127 |
| SHIP_03 | linjeskip `HERO_SOTL_01` (`Ship_31`) | 9 | 313 | 184 | −96…97 | −407…413 | −39…127 |
| SHIP_04 | spansk galeon (`Ship_41`) | 8 | 123 | 62 | −87…87 | −259…326 | −55…164 |
| SHIP_05 | (`Ship_51`) | 10 | 160 | 67 | −119…120 | −547…437 | −35…226 |
| SHIP_06 | fregatt (`Ship_63`) | 12 | 103 | 32 | −50…50 | −235…224 | −20…62 |
| SHIP_07 | man-of-war (`Ship_71`) | 9 | 65 | 6 | −78…78 | −306…386 | −74…120 |

Viktig før en ny type bygges:
- **cfg-formatet er ikke likt i alle filer.** I `Ship_11_2`, `Ship_12_2` og `Ship_31` stemmer kolonnene med skonnerten
  (`part NAVN id forelder sokkel null A B C tx ty tz rx ry rz skala`). I `Ship_21`…`Ship_72` ser kolonnene forskjøvet ut (ingen deler med
  A B C = 0 0 0, og `WHEEL_01` har tall i andre felt). UKJENT: hvordan de skal leses. `frame()` kan ikke brukes på dem uten kontroll.
- **Antall former:** SHIP_02–05 har 123–313 skrogbokser før dekksutstyret. Det er ANTATT at `.phs` tåler høyst 256 former
  (byggeskriptet holdt seg under det, ikke bevist). Bokser må trolig slås sammen.
- **Dekk i flere etasjer** (galeoner, linjeskip): heltens ståplass, kameraet og utgangspunktet må vurderes på nytt. UKJENT.
- **Størrelse:** fart og svingrate er like for alle båter (kraftmodus 5, hardkodede konstanter; BEVIST), og `skip.ini` justerer alle
  RC-skip likt. Et større skip vil styre som skonnerten. Rorpunktet (−40) ligger nær midten på et langt skip.
- **Ytelse** med 300 000+ punkter og flere skip samtidig er ikke målt.

## 8. Hvor resten står
- `rc-skonnert-fase1.md`: kartlegging, RCs skipssystem, delene i cfg.
- `rc-skonnert-fase2b.md`: `.phs`-format, akser, CBoat (helt, styring, flyting), konvertering, seil, første kjøretester, vannhullet, fall.
- `rc-skonnert-fase3-dekk.md`: dekk, sektorgrensen, vant, styring, fart, kanoner runde 1–8.
- `rc-fiendeskip-kartlegging.md`: fiendeskip, AI, helse, skade, brann, lyd, mannskap, rormann, kanonrekyl, krasjer.
- `rc-pirat-fiende.md`: musketpiraten og skademodellen.
- `rc-kollisjon-prosedyre.md`: `.phx`/`.phs`-koking og kollisjon generelt, musketten.
