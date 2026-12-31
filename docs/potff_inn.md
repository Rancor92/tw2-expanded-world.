# PotFF inn i én verden (potff2, 31.12.2026)

Kilde for metoden: WorldMerge 1.4a av youngneil1 (pakket ut med innoextract, ikke kjørt). Vi bruker samme grep, men bygger alt selv fra spillets egne filer.

## Slik virker det
- Hovedkampanjens oppsett er låst i kompilerte skript. PotFF-kampanjen styres av tekstfila `Parameters\CAMPAIGN_CONFIG_1.txt`. Verden lages derfor i PotFF-kampanjen.
- `Map = lag kart kol rad`: lag 0 = overflaten, 1–5 = egne lag for interiørkart. Verdensruta 26×50. Plasseringene er WorldMerges: PotFF 7 på (14,10), interiørene 8–12 i lag 1–5 på (10,10), hovedspillet 1 (13,14), 2 (20,20), 3 (13,21), 4 (15,25), 5 (22,12), 6 (17,25). Flerspillerkartene 13–24 er ikke med.
- `StartLevel = 1_F08_1` (Vakhmaar), `CampaignChapter = 0 -1`, `Horizont`/`Map_Sea` (PotFFs hav) kommentert bort som i WorldMerge. `ParametersContentFlag = 0x3` (grunnspill + PotFF) står fra før.
- Quester: `Quests\EW_WORLD.qtx/.dat/.lan` = hovedspillet (Update13 / Update_lan, nyeste) + PotFF (TWII_DLC_SP1). Ingen ID-kollisjoner utenom `Q_586` (PotFFs teleport til 8_A1_1, ingen viser til den), som får nummer `Q_5861` som i WorldMerge. `.dat` = "DLG\0", versjon 1, antall, dialogene etter hverandre: 783 + 442. `.lan`: 12167 + 5310 nøkler (81 felles formateringskoder, like).
- Hovedkampanjens filer (`TwoWorldsII.*`) er ikke endret. PotFF-sektorene ligger i `DLC_PIRATES_PC.wd` som før.
- WorldMerges skriptendringer (.eco) er spill-justeringer, ikke sammenslåing; ikke tatt med. Ikke tatt med: WorldMerges 727 egne quester, 838 `ExtraLocation`, XP-justeringer, flerspillerkart.

## Bygg
`tools/potff/make_potff_inn.py <ut.wd>` -> `ZZ_EWWorld_1.wd` (kilder i `tools/potff/kilder/`, PotFF-filene hentet med `hent_potff.bat`).

## Start (som WorldMerge)
Lag ny helt i hovedkampanjen, lagre, gå til hovedmenyen, start Pirates of the Flying Fortress og importer helten uten å gå opp i nivå. Helten skal stå i Vakhmaar.

## Uavklart
- Om dialog-fila tåler å bare legges etter hverandre (ikke parset; WorldMerge bygde sin på nytt).
- Hvordan man kommer mellom Antaloor og PotFF-øyene i den sammenslåtte verdenen.
- Om `Map_LevelHeaders.lhc` trenger PotFF-nivåene (WorldMerge har sin egen; vanilla PotFF har ingen).
