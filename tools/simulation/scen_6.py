from scen_5 import *

AREA_SPELLS = {5: (20, 8), 10: (35, 10), 15: (50, 12), 20: (60, 15), 30: (80, 18), 40: (100, 20)}
ROW_SIZE = 3


def area_spell_for(level):
    magnitude, feet = AREA_SPELLS[level]
    return fire(magnitude, 1, 'target', feet, name='Fire %d area %dft' % (magnitude, feet))


def gear_for(level):
    if level <= 5:
        return IRON, 'iron_shield', 'steel longsword', 'longblade', 'nord'
    if level <= 10:
        return ORCISH, 'orcish_towershield', 'dwarven war axe', 'axe', 'orc'
    if level <= 20:
        return EBONY, 'ebony_shield', 'ebony war axe', 'axe', 'orc'
    if level <= 30:
        return DAEDRIC, 'daedric_shield', 'daedric war axe', 'axe', 'orc'
    return DAEDRIC, 'daedric_towershield', 'daedric claymore', 'longblade', 'nord'


def group_fighter(mode, level):
    pieces, shield, weapon, skill, race = gear_for(level)
    return fighter(mode, level, weapon, pieces, shield, wskill=skill, race=race, name='Fighter')


def form(actors, x0, spacing, lateral):
    for i, a in enumerate(actors):
        a.x = float(x0 + (i // ROW_SIZE) * spacing)
        a.y = float(((i % ROW_SIZE) - (ROW_SIZE - 1) / 2.0) * lateral)
    return actors


def numbered(rid, count, label, **kw):
    return [creature(rid, 800, '%s %d' % (label, i + 1), **kw) for i in range(count)]


def mixed(rid_a, count_a, rid_b, count_b, label_a, label_b, **kw):
    return numbered(rid_a, count_a, label_a, **kw) + numbered(rid_b, count_b, label_b, **kw)


def camp(count, level, weapon, pieces):
    return [npc('Bandit %d' % (i + 1), level, 'fighter', pieces=pieces, weapon=weapon, prims=('longblade', 'heavy'), extra_skills={'heavy': 30 + level * 2, 'longblade': 35 + level * 3, 'axe': 35 + level * 3})
            for i in range(count)]


def sixth_house(level):
    if level <= 10:
        slaves = [creature('ash_slave', 800, 'Ash Slave %d' % (i + 1), ai=[(SPARK, chance_p(0.5))]) for i in range(3)]
        zombies = numbered('ash_zombie', 2, 'Ash Zombie')
        cultists = [npc('Cultist %d' % (i + 1), 8, 'fighter', pieces=CHITIN, weapon='steel war axe', prims=('axe', 'light')) for i in range(2)]
        return slaves + zombies + cultists
    if level <= 20:
        return ghouls(3, 800) + [creature('ash_slave', 800, 'Ash Slave %d' % (i + 1), ai=[(SPARK, chance_p(0.5))]) for i in range(3)] + numbered('ash_zombie', 2, 'Ash Zombie')
    return ghouls(5, 800) + [creature('ash_slave', 800, 'Ash Slave %d' % (i + 1), ai=[(SPARK, chance_p(0.5))]) for i in range(4)] + [fandril(800)]


def daedra(level):
    if level <= 20:
        return numbered('dremora', 3, 'Dremora', shield=20)
    if level <= 30:
        return numbered('dremora_lord', 2, 'Dremora Lord', shield=20) + numbered('dremora', 2, 'Dremora', shield=20) + numbered('daedroth', 1, 'Daedroth', shield=30)
    return numbered('golden saint', 3, 'Golden Saint', extra_abil={'lightningshield': 3}) + numbered('dremora_lord', 2, 'Dremora Lord', shield=20)


def dwemer(level):
    if level <= 15:
        return numbered('centurion_spider', 4, 'Centurion Spider') + [creature('centurion_sphere', 800, 'Centurion Sphere %d' % (i + 1), extra_abil={'lightningshield': 3}) for i in range(2)] + numbered('centurion_steam', 1, 'Steam Centurion')
    return numbered('centurion_spider', 6, 'Centurion Spider') + [creature('centurion_sphere', 800, 'Centurion Sphere %d' % (i + 1), extra_abil={'lightningshield': 3}) for i in range(3)] + numbered('centurion_steam_advance', 2, 'Advanced Steam Centurion')


def bandit_camp(level):
    if level <= 5:
        return camp(5, 4, 'iron longsword', IRON)
    if level <= 10:
        return camp(6, 9, 'steel longsword', STEEL)
    return camp(6, 16, 'dwarven war axe', ORCISH)


GROUPS = {
    'cliff racers': (lambda level: {5: numbered('cliff racer', 5, 'Cliff Racer'), 10: mixed('cliff racer', 5, 'cliff racer_blighted', 3, 'Cliff Racer', 'Blighted Cliff Racer'),
                                    20: mixed('cliff racer', 6, 'cliff racer_blighted', 6, 'Cliff Racer', 'Blighted Cliff Racer')}[level], 140, 160),
    'kagouti': (lambda level: {5: numbered('kagouti', 4, 'Kagouti'), 10: mixed('kagouti', 4, 'kagouti_blighted', 2, 'Kagouti', 'Blighted Kagouti'),
                               20: mixed('kagouti', 5, 'kagouti_blighted', 4, 'Kagouti', 'Blighted Kagouti')}[level], 170, 150),
    'rats': (lambda level: {5: numbered('rat', 9, 'Rat'), 10: numbered('rat', 14, 'Rat')}[level], 60, 70),
    'bandit camp': (bandit_camp, 120, 140),
    'Sixth House': (sixth_house, 130, 120),
    'daedra': (daedra, 160, 160),
    'Dwemer ruin': (dwemer, 130, 130),
    'corprus stalkers': (lambda level: {10: numbered('corprus_stalker', 5, 'Corprus Stalker'), 20: mixed('corprus_stalker', 6, 'corprus_lame', 4, 'Corprus Stalker', 'Lame Corprus'),
                                        30: mixed('corprus_stalker', 8, 'corprus_lame', 6, 'Corprus Stalker', 'Lame Corprus')}[level], 130, 130),
}
GROUP_LEVELS = {'cliff racers': (5, 10, 20), 'kagouti': (5, 10, 20), 'rats': (5, 10), 'bandit camp': (5, 10, 20), 'Sixth House': (10, 20, 30), 'daedra': (20, 30, 40),
                'Dwemer ruin': (15, 30), 'corprus stalkers': (10, 20, 30)}
GROUP_TEXT = {
    'cliff racers': 'a flock of cliff racers diving from the sky in loose rows',
    'kagouti': 'a kagouti herd charging in tight rows',
    'rats': 'a swarm of rats running in a tight pack',
    'bandit camp': 'a bandit camp rushing out from around its fire',
    'Sixth House': 'a Sixth House mob of ash creatures and cultists shuffling down a tomb corridor',
    'daedra': 'a group of daedra stepping out of a gate',
    'Dwemer ruin': 'a Dwemer ruin releasing spiders, spheres and steam centurions',
    'corprus stalkers': 'a crowd of corprus creatures shambling forward',
}


def group_enemies(name, level, mode=None):
    factory, spacing, lateral = GROUPS[name]
    return form(factory(level), 900, spacing, lateral)


def mage_group_tactics(level):
    single = fire(fmag(level))
    area = area_spell_for(level)
    shield = shield_sp(20 + level // 2, 30)

    def tact(mode):
        return [('single nuke', rules(r_cast(single), r_melee())),
                ('area nuke', rules(r_cast_area(area, 2), r_cast(single), r_melee())),
                ('area nuke only', rules(r_cast_area(area, 1), r_melee())),
                ('shield + area nuke', rules(r_buff(shield, 'shield', reserve=area.cost(mode) * 2), r_cast_area(area, 2), r_cast(single), r_melee())),
                ('kite + area nuke', rules(r_cast_area(area, 2), r_cast(single), r_kite(420, cond=lambda f, p, t: p.mag >= area.cost(f.mode) and slow_foe(f, p, t)), r_melee()))]
    return tact


def add_group_pair(base_id, name, level):
    text = GROUP_TEXT[name]
    count = len(group_enemies(name, level))
    limit = 200 if level >= 20 else 150

    def build_mage(mode, v=None):
        return mage_pc(mode, level, race='breton'), [group_enemies(name, level)]

    def build_fighter(mode, v=None):
        return group_fighter(mode, level), [group_enemies(name, level)]
    add(id=base_id, title='L%d mage vs %s (%d enemies)' % (level, name, count), level=level, build=build_mage, tactics=mage_group_tactics(level), limit=limit, group=name, role='mage', kind='group',
        story='A Breton mage meets %s. Every enemy starts in rows of %d. A single-target Fire %d and an area Fire %d spell with a radius of %d ft are on the bar.' % (text, ROW_SIZE, fmag(level), AREA_SPELLS[level][0], AREA_SPELLS[level][1]))
    add(id=base_id + 1, title='L%d fighter vs %s (%d enemies)' % (level, name, count), level=level, build=build_fighter, policy=MELEE, limit=limit, group=name, role='fighter', kind='group',
        story='The best-armed fighter the level can afford meets the same enemies in the same formation, for comparison with the mage.')


def groups():
    next_id = 58
    for name in GROUPS:
        for level in GROUP_LEVELS[name]:
            add_group_pair(next_id, name, level)
            next_id += 2


groups()
