import data
from chars import *
from sim import E, Spell

IRON = data.set_pieces('iron')
STEEL = data.set_pieces('steel')
CHITIN = data.set_pieces('chitin')
NETCH = data.set_pieces('netch')
BONEMOLD = data.set_pieces('bonemold')
ORCISH = data.set_pieces('orcish')
DWEMER = data.set_pieces('dwemer')
EBONY = data.set_pieces('ebony')
GLASS = data.set_pieces('glass')
DAEDRIC = data.set_pieces('daedric')
IMPERIAL = data.set_pieces('imperial')

SC = []


def add(**kw):
    SC.append(kw)
    return kw


def bandits(n, level=3, x0=900, kind='fighter'):
    out = []
    for i in range(n):
        out.append(npc('Bandit %d' % (i + 1), level, kind, pieces=IRON, weapon='iron longsword', prims=('longblade', 'heavy'), x=x0 + 70 * i,
                       extra_skills={'heavy': 30 + level * 2, 'longblade': 35 + level * 3}))
    return out


def mage_pc(mode, level, name='Mage', race='breton', spells=(), sign='mage', weapon='iron dagger', **kw):
    return pc(name, level, mode, race, ('int', 'wil'), prims=('destruction',), secs=('alteration',), sign=sign, weapon=weapon,
              extra_skills={'shortblade': 20 + level, 'unarmored': 25 + level}, **kw)


def melee_fallback():
    return r_melee()


FIRE_MAG = {1: 15, 3: 20, 5: 25, 8: 35, 10: 50, 12: 55, 15: 70, 18: 80, 20: 90, 25: 100, 30: 100, 35: 100, 40: 100}


def fmag(level):
    ks = [k for k in FIRE_MAG if k <= level]
    return FIRE_MAG[max(ks)]


def fighter(mode, level, weapon, pieces, shield=None, race='nord', wskill='longblade', armor='heavy', name='Fighter', potions=None, **kw):
    return pc(name, level, mode, race, ('str', 'end', 'agi'), prims=(wskill, armor), secs=('block',), weapon=weapon, pieces=pieces, shield=shield,
              potions=potions, extra_skills={'athletics': 40 + level}, **kw)


def archer(mode, level, bow, ammo, pieces, race='bosmer', name='Archer', potions=None, **kw):
    return pc(name, level, mode, race, ('agi', 'spd', 'end'), prims=('marksman', 'light'), secs=('sneak',), weapon=bow, ammo=ammo, pieces=pieces,
              potions=potions, extra_skills={'athletics': 45 + level, 'shortblade': 20 + level}, **kw)


def thief(mode, level, weapon, pieces, race='khajiit', name='Thief', potions=None, **kw):
    return pc(name, level, mode, race, ('agi', 'spd', 'str'), prims=('shortblade', 'light'), secs=('sneak',), weapon=weapon, pieces=pieces,
              potions=potions, extra_skills={'athletics': 45 + level}, **kw)


def spellsword(mode, level, weapon, pieces, shield=None, race='dunmer', name='Spellsword', potions=None, wskill='longblade', **kw):
    return pc(name, level, mode, race, ('str', 'int', 'end', 'wil'), prims=(wskill, 'destruction'), secs=('medium', 'block'), weapon=weapon, pieces=pieces,
              shield=shield, potions=potions, extra_skills={'athletics': 35 + level}, **kw)


SPARK = record_spell('spark')
FIREBALL = record_spell('fireball')
FLAMEBOLT = record_spell('flamebolt')
FROSTBOLT = record_spell('frost bolt')
SHOCKBALL = record_spell('shockball')
LIGHTNING = record_spell('lightning bolt')


def chance_p(prob):
    return lambda f, a, t: f.rng.random() < prob


def not_active(key):
    return lambda f, a, t: a.mag_of(key) == 0


def ai_cast_self(sp, key):
    return (sp, lambda f, a, t: a.mag_of(key) == 0)


def rng_far(minrange=300):
    return lambda f, a, t: gap(a, t) > minrange
