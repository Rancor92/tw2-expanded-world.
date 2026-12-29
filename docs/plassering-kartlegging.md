# Plassere figurer, handlere, quest-givere og props uten `Create` (kartlegging 29.12)

Kilde: World Merge 1.4a (`~/Downloads/Worldmerge_1.4a_setup.exe`, pakket ut med innoextract, ikke kjørt) sammenlignet med TW2s egne filer.

## Funn

- **Quest-figurer står ikke i sektorfila.** `Map_1_f08_1.lnd` og `Map_5_A01.lnd` har ingen NPC- eller ORC-klasser i typelista (monstre som GOBLIN står der). BEVIST.
- **Hver sektor har en nummerert punktliste rett etter markørblokken**: u32 nummer, u32 type (1/2), u16 ×4, tre floats (x, y, z), u32 0, og en streng (`GIVER`, `go`, «Dar Pha goes on the other side» …). Nummer 100, 101, 102 … i `Map_1_f08_1.lnd` er de samme numrene som quest-figurene NPC_100, NPC_101, NPC_102 i 1_F8_1. BEVIST at numrene stemmer. ANTATT at figuren settes på punktet med sitt nummer.
- **`quests\TwoWorldsII.qtx` (tekst) setter figurene inn**: `NPC <navn> <id> <?> <punkt> <nivå> <punkt> 25 (null) SMALL <True/False> <klasse> 0 False`. Eksempel: `NPC NPC_100 100 8 100 1_F8_1 100 25 (null) SMALL False ORC_ASSASIN 0 False`. Klassen ligger i `.par` (NPC_6000 i World Merges `TwoWorldsDLC_PotFF.par`, 53 felt, ansikt `PRESETS\NPC_6000_FACE02.cmp`). Quester (`QUEST`, `ACTION`, `AOQ`, `FC`, `REWARD`, `GIVER`, `LOCATION`) står i samme fil. `TwoWorldsII.dat` er dialogene (DLG).
- **`Levels\Map_LevelHeaders.lhc`** er et forråd med hodet, markørene og punktlista til hver sektor (127 nivåer). World Merge leverer sin egen sammen med de 110 sektorene den endrer. Trolig leser spillet punktene derfra uten å laste sektoren, så en ny punkt må inn begge steder. ANTATT.
- **World Merge** slår sammen hovedspillet og PotFF i én quest-fil: 397 nye NPC-linjer, de fleste PotFF-figurer (nivå 7_*, 8–12) og flerspillerkartene (20_a01, 23_a01 …). Den lager ingen nye handlere. Den endrer bare hva butikkene selger, i `.par`. Readme-en sier at ny start kreves («will not work (properly) with old savegames»).
- **Butikker** lages av spillets skript `Scripts\Campaigns\Missions\TwoWorlds2Shops.eco` (kompilert; navn som `CreateShopUnit`, `CreatePotionShop`, `GetShopType`). Formatet for `.eco` er ikke kartlagt.

## Hva det betyr for oss

| Hva | Vei | Status |
|---|---|---|
| Props | Sektorfilas objektliste | BEVIST på RC-øya (props, krabber) |
| Quest-givere og faste figurer | Punkt i sektorfila (+ `.lhc`) + `NPC`-linje i `.qtx` + klasse i `.par` | Formatet kjent; ikke prøvd |
| Handlere | Som quest-figurer, butikken fra exe-en (som Shipwright i dag) eller fra `.eco` | Ikke prøvd |
| Quester | `QUEST`-blokker i `.qtx`, dialog i `.dat`, tekst i `.lan` | Formatet ikke kartlagt i detalj |

Uavklart: om nye `.qtx`-figurer og punkter virker i et lagret spill, eller bare i en ny start, slik World Merge krever.
