from scen_2 import *

POISONBLOOM = record_spell('poisonbloom')
SHOCKBLOOM = record_spell('shockbloom')
FIREBLOOM = record_spell('firebloom')
DIRE_SHOCK = record_spell('dire shockball')
FIRE_STORM = record_spell('fire storm')
PARALYSIS = record_spell('paralysis')
WRATH = record_spell('wrath of araynys')
HAND = record_spell('hand of araynys')
SHOCKSHIELD_ABIL = {'lightningshield': 3}


def S29():
    def build(mode, v=None):
        p = fighter(mode, 15, 'ebony war axe', EBONY, 'ebony_shield', race='orc', wskill='axe', name='Orc Knight')
        d = creature('daedroth', 900, shield=30, ai=[(POISONBLOOM, chance_p(0.3)), (SHOCKBLOOM, chance_p(0.3))])
        return p, [[d]]
    add(id=29, title='L15 fighter vs daedroth', level=15, build=build, policy=MELEE, limit=150,
        story='An Orc knight in ebony meets a daedroth that wears Third Barrier and spits poison and shock blooms.')


def S30():
    fb = fire(fmag(15))
    dh = drainh(200)

    def build(mode, v=None):
        p = mage_pc(mode, 15)
        d = creature('daedroth', 1000, shield=30, ai=[(POISONBLOOM, chance_p(0.3)), (SHOCKBLOOM, chance_p(0.3))])
        return p, [[d]]
    add(id=30, title='L15 mage vs daedroth', level=15, build=build, tactics=mage_tactics(fb, shield_sp(27, 30), alts=[('Drain Health 200', dh), ('Damage Health', dmgh(fmag(15)))]), limit=150,
        story='A Breton mage at 1000 units faces a daedroth. It has 180 health and regenerates.')


def S31():
    def build(mode, v=None):
        p = thief(mode, 15, 'glass dagger', GLASS, name='Assassin')
        m = npc('Telvanni Mage', 15, 'mage', race_mag=0.5, prims=('destruction', 'alteration'), ranged=True, extra_skills={'destruction': 75}, unaware=True,
                ai=[(FLAMEBOLT, None), (LIGHTNING, None), (record_spell('second barrier'), not_active('shield'))])
        m.x = 150
        return p, [[m]]
    add(id=31, title='L15 assassin sneak attack on a Telvanni mage', level=15, build=build, policy=MELEE, limit=90, sneak=True,
        story='A Khajiit assassin creeps up to an unaware Telvanni mage and tries to finish him with a x4 backstab.')


def S32():
    def build(mode, v=None):
        p = fighter(mode, 16, 'ebony war axe', EBONY, 'ebony_shield', race='orc', wskill='axe', name='Barbarian')
        return p, [[creature('ogrim', 800)]]
    add(id=32, title='L16 barbarian vs ogrim', level=16, build=build, policy=MELEE, limit=150,
        story='An Orc barbarian with an ebony war axe fights an ogrim that regenerates and ignores normal weapons.')


def ghouls(n, x0=900):
    return [creature('ash_ghoul', x0 + 90 * i, 'Ash Ghoul %d' % (i + 1), ai=[(SPARK, chance_p(0.4))], shield=10) for i in range(n)]


def S33():
    def build(mode, v=None):
        p = fighter(mode, 18, 'ebony longsword', EBONY, 'ebony_towershield', race='imperial', wskill='longblade', name='Knight')
        return p, [ghouls(2)]
    add(id=33, title='L18 knight with tower shield vs 2 ash ghouls', level=18, build=build, policy=MELEE, limit=180,
        story='An Imperial knight in ebony with a tower shield holds a Sixth House corridor against two ash ghouls.')


def S34():
    fb = fire(fmag(20))
    area = fire(40, 1, 'target', 10, name='Fire 40 area 10ft')
    fr = frost(fmag(20))

    def build(mode, v=None):
        p = mage_pc(mode, 20, race='breton')
        return p, [ghouls(3, 600)]
    sa = summon('summongoldensaint', 60)
    base = mage_tactics(fb, shield_sp(30, 30), alts=[('Frost', fr), ('Fire area', area), ('Damage Health', dmgh(fmag(20)))])

    def tact(mode):
        return base(mode) + [('Golden Saint + Fire', rules(r_summon(sa), r_cast(fb), r_melee()))]
    add(id=34, title='L20 Breton archmage vs 3 ash ghouls in a Dagoth Ur tomb', level=20, build=build, tactics=tact, limit=180,
        story='A Breton archmage meets three ash ghouls. Each carries Reflect 20 and Spark. The mage also owns Summon Golden Saint.')


def S35():
    sa = summon('summongoldensaint', 60)
    dr = summon('summondremora', 60)
    fb = fire(fmag(20))

    def build(mode, v=None):
        p = pc('Summoner', 20, mode, 'breton', ('int', 'wil'), prims=('conjuration',), secs=('destruction', 'mysticism'), sign='mage', weapon='iron dagger', extra_skills={'shortblade': 40})
        en = [creature('ash_zombie', 900 + 70 * i, 'Ash Zombie %d' % (i + 1)) for i in range(2)] + [creature('ash_slave', 1100 + 70 * i, 'Ash Slave %d' % (i + 1), ai=[(SPARK, chance_p(0.4))], shield=10) for i in range(1)]
        return p, [en]

    def tact(mode):
        return [('Golden Saint + Fire', rules(r_summon(sa), r_cast(fb), r_melee())), ('Dremora x2 + Fire', rules(r_summon(dr, 2), r_cast(fb), r_melee())), ('Fire only', rules(r_cast(fb), r_melee()))]
    add(id=35, title='L20 summoner vs 2 ash zombies and 1 ash slave', level=20, build=build, tactics=tact, limit=180,
        story='A Breton summoner calls a Golden Saint or Dremora to hold the line against a Sixth House mob.')


def S36():
    fb = fire(fmag(20))

    def build(mode, v=None):
        p = mage_pc(mode, 20, race='breton', sign='atronach', name='Atronach Mage')
        ms = []
        for i in range(2):
            m = npc('Telvanni Mage %d' % (i + 1), 18, 'mage', race_mag=0.5, prims=('destruction', 'alteration'), ranged=True, extra_skills={'destruction': 70},
                    ai=[(FLAMEBOLT, None), (LIGHTNING, None), (FROSTBOLT, None)])
            m.x = 900 + 90 * i
            ms.append(m)
        return p, [ms]
    add(id=36, title='L20 Atronach mage vs 2 Telvanni mages', level=20, build=build, tactics=mage_tactics(fb, shield_sp(30, 30), alts=[('Damage Health', dmgh(fmag(20)))]), limit=180,
        story='A Breton under the Atronach sign fights two Telvanni mages. Spell Absorption refunds the cost of each bolt it catches.')


def S37():
    bl = bound('boundlongsword', 60)
    fa = S('Fortify Attack 30/30s', E('fortifyattack', 30, 30, 'self'))
    sh = shield_sp(30, 30)

    def build(mode, v=None):
        p = pc('Battlemage', 20, mode, 'dunmer', ('str', 'int', 'wil', 'end'), prims=('conjuration', 'longblade'), secs=('medium', 'alteration'), sign='mage', pieces=data.set_pieces('bonemold'),
               shield='bonemold_towershield', extra_skills={'athletics': 55, 'medium': 80})
        en = [creature('corprus_stalker', 800, 'Corprus Stalker 1'), creature('corprus_stalker', 870, 'Corprus Stalker 2'), creature('corprus_lame', 940, 'Corprus Lame 1'), creature('corprus_lame', 1010, 'Corprus Lame 2')]
        return p, [en]

    def policy(mode, v=None):
        return rules(r_buff(bl, 'bound_active', cond=lambda f, p: p.bound is None), r_buff(sh, 'shield'), r_buff(fa, 'fortifyattack'), r_melee())
    add(id=37, title='L20 bound-weapon battlemage vs 4 corprus creatures', level=20, build=build, policy=policy, limit=180,
        story='A Dunmer battlemage summons a bound longsword and wades into a Sixth House corprus pack.')


def S39():
    def build(mode, v=None):
        p = archer(mode, 20, 'daedric long bow', 'ebony arrow', GLASS)
        return p, [[creature('dremora_lord', 1000, shield=40)]]
    add(id=39, title='L20 archer vs Dremora lord', level=20, build=build, limit=180,
        policy=lambda mode, v=None: rules(r_kite(300), r_shoot(), r_melee()),
        story='A glass-clad Bosmer archer with ebony arrows backs away from a Dremora lord and keeps shooting.')


def S40():
    def build(mode, v=None):
        p = fighter(mode, 25, 'ebony war axe', EBONY, 'ebony_towershield', race='orc', wskill='axe', name='Knight')
        h = [creature('hunger', 800 + 80 * i, 'Hunger %d' % (i + 1), ai=[(PARALYSIS, lambda f, a, t: f.dist(a, t) < 170 and t.paralyzed_until <= f.t)]) for i in range(2)]
        return p, [h]
    add(id=40, title='L25 knight vs 2 hungers', level=25, build=build, policy=MELEE, limit=180,
        story='An Orc knight fights two hungers. Their touch Paralysis leaves him standing still while they hit with x1.5 damage.')


for fn in (S29, S30, S31, S32, S33, S34, S35, S36, S37, S39, S40):
    fn()
