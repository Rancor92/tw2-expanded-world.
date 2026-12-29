import editordef, re, collections
TA = {  # gruppesti -> engelsk kategorinavn
 'DLC / Ship': 'Ship and harbour', 'DLC / I6 addons': 'Pirate island addons', 'DLC / I5 addons': 'Pirate desert addons', 'DLC / I9 addons': 'Pirate Ashos addons',
 'DLC / camp': 'Pirate camp', 'DLC / farma': 'Farm ruins and walls',
 'LAND_1 / Fishermans village': 'Fishermans village', 'LAND_1 / Furniture': 'Village furniture',
 'LAND_2 / Structures': 'Structures', 'LAND_2 / Vidon camps': 'Vidon camps',
 'LAND_3 - Tainted zone / Ashos_sw / Houses & Tarraces': 'Ashos houses', 'LAND_3 - Tainted zone / Ashos_sw / Addons': 'Ashos addons', 'LAND_3 - Tainted zone / Ashos_sw / Furniture': 'Ashos furniture',
 'LAND_3 - Tainted zone / Camp': 'Tainted camp', 'LAND_3 - Tainted zone / Castle': 'Tainted castle', 'LAND_3 - Tainted zone / Ruins': 'Ruins',
 'LAND_3 - Tainted zone / Oswaroth_sw / Houses': 'Oswaroth houses', 'LAND_3 - Tainted zone / Oswaroth_sw / Addons': 'Oswaroth addons', 'LAND_3 - Tainted zone / Oswaroth_sw / Furniture': 'Oswaroth furniture',
 'LAND_3 - Tainted zone / Oswaroth_sw / Walls': 'Oswaroth walls', 'LAND_3 - Tainted zone / Oswaroth_sw / Destroyed addons': 'Oswaroth destroyed',
 'LAND_4 - Castle / Castle Addons': 'Castle addons', 'LAND_4 - Castle / Castle Blocks': 'Castle blocks',
 'LAND_5 - Desert / HOUSES village': 'Desert village houses', 'LAND_5 - Desert / HOUSES Town Poor': 'Desert town houses poor', 'LAND_5 - Desert / HOUSES Town Rich': 'Desert town houses rich',
 'LAND_5 - Desert / ADDONS': 'Desert addons', 'LAND_5 - Desert / Furniture': 'Desert furniture', 'LAND_5 - Desert / TOWN WALLS': 'Desert town walls', 'LAND_5 - Desert / Tent': 'Desert tents',
 'LAND_5 - Desert / workshop': 'Desert workshop', 'LAND_5 - Desert / CAMP Varn': 'Desert camp', 'LAND_5 - Desert / OLD SHIP': 'Old ship', 'LAND_5 - Desert / ROADBLOCK': 'Desert addons',
 'LAND_5 - Desert / TEMPLE': 'Desert temple', 'LAND_5 - Desert / roadsing': 'Road signs', 'LAND_5 - Desert / MAGESGUILD': 'Mages guild',
 'LAND_6 / Village 06 / HOUSES': 'Swamp village houses', 'LAND_6 / Village 06 / HOUSES MULTI': 'Swamp village houses 2', 'LAND_6 / Village 06 / ADDONS': 'Swamp village addons',
 'LAND_6 / Village 06 / FURNITURE': 'Swamp village furniture', 'LAND_6 / Village 06 / WELLS': 'Wells', 'LAND_6 / WALL': 'Swamp walls', 'LAND_6 / Workshop': 'Swamp workshop',
 'LAND_6 / MINE / Huts': 'Mine', 'LAND_6 / MINE / Wood': 'Mine', 'LAND_6 / MINE / Addons': 'Mine',
 'LAND_9 / House': 'New Ashos houses', 'LAND_9 / Addons': 'New Ashos addons', 'LAND_9 / Furniture': 'New Ashos furniture',
 'CAMP Bandits': 'Bandit camp',
}
def valg():
    u = editordef.les(); ut = collections.OrderedDict()
    for e in u:
        g = ' / '.join(e['gruppe'])
        if g in TA and not e['navn'].startswith(('=', '-')): ut.setdefault(TA[g], []).append(e)
    return ut
if __name__ == '__main__':
    v = valg(); print(sum(len(x) for x in v.values()), len(v))
    for k, l in v.items(): print(len(l), k, ' | '.join(sorted(set(re.sub(r' \d+$', '', e['navn']) for e in l)))[:600])
