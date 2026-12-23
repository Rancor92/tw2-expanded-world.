# RC-øyimport og kollisjon – utviklerverktøy

Skriptene som ble brukt til å importere Raven's Cry-øya Dead Man's Treasure (RC 37_B02) til TW2 og lage
kollisjonen som er godkjent i spillet (22.12.2026). De er ikke en del av installeren. Prosedyren og alle regler
står i `docs/rc-kollisjon-prosedyre.md` (§0 er kortversjonen).

Mappestrukturen er den samme som i arbeidsområdet (`/home/claude/...`), og skriptene bruker de absolutte stiene
derfra. Kopier mappene tilbake til `/home/claude/` for å kjøre dem som før.

| Mappe | Hva |
|---|---|
| `re/` | `lndconv.py` (RC LN v21 → TW2 LN v3), sporing av spillenes egne lesere i emulator (`trace_tw2.py`, `trace_rc.py`, `emu.py`) |
| `island/` | `make_island.py` (sektoren), `assets.py` (modeller, teksturer, kollisjon), `pack_island.py` (wd-er < 23 MB) |
| `physx/py/` | `nxcook.py`: TW2s egen `PhysXCooking.dll` (2.8.3) kjørt i emulator. DLL-en ligger ikke her: den hentes fra TW2-installasjonens PhysX-installer |
| `diag/` | kontroller: aksefølge (`order.py`), referansesteinen (`verify_ref.py`), objektdiff, skalasjekk, vannregel |
| `ab/` | kollisjonskandidat (`gen_phx_candidate.py`, `verify_candidate.py`, `pack_phxfix.py`, `pack_swap.py`), krabber, props |
| `wdtool.py` | leser og pakker wd-arkiver (nøkkelen hentes fra brukerens egen exe) |

Ingen spillfiler ligger her: bare kode. Utdrag fra spillene, `.pkl`-disassembly og `.lnd`/`.wd` er holdt utenfor.
