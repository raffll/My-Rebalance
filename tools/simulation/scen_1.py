from scen_a import *

MELEE = lambda mode, v=None: rules(r_melee())


ELEM_RES = {'firedamage': 'resistfire', 'frostdamage': 'resistfrost', 'shockdamage': 'resistshock', 'poison': 'resistpoison'}


def dot_rules(mag, dur=4):
    out = []
    for mk, eid in ((fire, 'firedamage'), (frost, 'frostdamage'), (shock, 'shockdamage'), (None, 'poison')):
        sp = mk(mag, dur, name='%s %d/%ds' % (eid, mag, dur)) if mk else S('poison %d/%ds' % (mag, dur), E('poison', mag, dur, 'target'))
        res = ELEM_RES[eid]
        out.append(r_cast(sp, cond=lambda f, p, t, sp=sp, res=res: not active_on(t, sp) and t.mag_of(res) < 60))
    return out


def slow_foe(f, p, t):
    return t.run_speed(f.speedmult) < 0.7 * p.run_speed(f.speedmult)


def mage_pol(mode, main, shield=None, extra=(), pots=(), kite=0, dots=0):
    rs = list(pots)
    if shield:
        rs.append(r_buff(shield, 'shield', reserve=main.cost(mode) * 2))
    rs += list(extra)
    if kite:
        rs.append(r_kite(kite, cond=lambda f, p, t: p.mag >= main.cost(f.mode) and slow_foe(f, p, t)))
    if dots:
        rs += dot_rules(dots)
    rs += [r_cast(main), r_melee()]
    return rules(*rs)


def mage_tactics(main, shield=None, extra=(), pots=(), alts=()):
    mmag = int(main.effects[0]['mag'][0])
    dmag = max(10, int(mmag * 0.5))

    def f(mode):
        out = [('nuke only', mage_pol(mode, main, None, extra, pots)), ('kite + nuke', mage_pol(mode, main, None, extra, pots, kite=420)),
               ('DoT stack', mage_pol(mode, main, None, extra, pots, dots=dmag)), ('kite + DoT stack', mage_pol(mode, main, None, extra, pots, kite=420, dots=dmag))]
        if shield:
            out.append(('shield + nuke', mage_pol(mode, main, shield, extra, pots)))
            out.append(('shield + DoT stack', mage_pol(mode, main, shield, extra, pots, dots=dmag)))
        for lab, m2 in alts:
            out.append((lab, mage_pol(mode, m2, None, extra, pots)))
            if shield:
                out.append((lab + ' + shield', mage_pol(mode, m2, shield, extra, pots)))
        return out
    return f


def duel_fighter(mode, level, name='Fighter'):
    if level <= 5:
        g = (IRON, 'iron_shield', 'steel longsword')
    elif level <= 10:
        g = (ORCISH, 'orcish_towershield', 'dwarven war axe')
    elif level <= 20:
        g = (EBONY, 'ebony_shield', 'ebony war axe')
    elif level <= 30:
        g = (DAEDRIC, 'daedric_shield', 'daedric war axe')
    else:
        g = (DAEDRIC, 'daedric_towershield', 'daedric claymore')
    wsk = 'axe' if 'axe' in g[2] else 'longblade'
    f = fighter(mode, level, g[2], g[0], g[1], wskill=wsk, name=name, race='orc' if wsk == 'axe' else 'nord')
    f.team = 'e'
    f.x = 800.0
    return f


def duel_mage(mode, level, name='Mage'):
    return mage_pc(mode, level, name)


def add_duel(i, level, dist=1200):
    def build(mode, v=None):
        p = duel_mage(mode, level)
        f = duel_fighter(mode, level)
        f.x = float(dist)
        return p, [[f]]

    main = fire(fmag(level))
    sh = shield_sp(20 + level // 2, 30)
    where = 'in the open at about 20 m' if dist >= 1000 else 'ambushed at about 4 m'
    add(id=i, title='L%d mage vs fighter duel (%s)' % (level, 'open ground' if dist >= 1000 else 'close ambush'), level=level, build=build, duel=True,
        tactics=mage_tactics(main, sh, alts=[('Damage Health', dmgh(fmag(level)))]), limit=150,
        story='Same-level PvP duel: a Breton mage (Mage birthsign) meets a fighter %s. The fighter has the best armor and weapon the level can afford.' % where)


def S01():
    def build(mode, v=None):
        p = fighter(mode, 1, 'iron longsword', IRON, 'iron_shield', wskill='longblade', armor='heavy')
        return p, [[creature('kagouti', 700)]]
    add(id=1, title='L1 Nord warrior vs kagouti', level=1, build=build, policy=MELEE, limit=90,
        story='A fresh Nord warrior meets a kagouti on the road to Seyda Neen.')


def S02():
    sp = fire(15)

    def build(mode, v=None):
        p = mage_pc(mode, 1, race='breton')
        return p, [[creature('kagouti', 700)]]
    add(id=2, title='L1 Breton mage vs kagouti', level=1, build=build, limit=90,
        tactics=mage_tactics(sp),
        story='A starting Breton mage casts Fire 15 at a charging kagouti, then falls back on a dagger.')


def S03():
    def build(mode, v=None):
        p = archer(mode, 2, 'long bow', 'iron arrow', CHITIN)
        return p, [[creature('cliff racer', 500 + 120 * i, 'Cliff Racer %d' % (i + 1)) for i in range(3)]]
    add(id=3, title='L2 Bosmer archer vs 3 cliff racers', level=2, build=build, limit=90,
        policy=lambda mode, v=None: rules(r_shoot(), r_melee()),
        story='Three cliff racers dive at a young archer on the Ascadian Isles road.')


def S04():
    def build(mode, v=None):
        p = thief(mode, 3, 'steel shortsword', NETCH)
        bs = bandits(2, 3, 160)
        bs[0].unaware = True
        for b in bs[1:]:
            b.unaware = False
        bs[1].x = 500
        return p, [bs]
    add(id=4, title='L3 Khajiit assassin opens on two bandits', level=3, build=build, limit=90, sneak=True,
        policy=lambda mode, v=None: rules(r_melee()),
        story='A sneaking Khajiit stabs an unaware bandit first. A second one wakes up and charges.')


def S05():
    sp = fire(15, 1, 'touch', name='Fire Touch 15')

    def build(mode, v=None):
        p = spellsword(mode, 3, 'iron longsword', IRON, 'iron_shield', race='dunmer')
        return p, [[creature('kwama warrior', 600 + 80 * i, 'Kwama Warrior %d' % (i + 1)) for i in range(2)]]

    def policy(mode, v=None):
        return rules(r_cast(sp, cond=lambda f, p, t: f.dist(p, t) <= f.reach(p) + 10, maxrange=200), r_melee())
    add(id=5, title='L3 Dunmer spellsword vs 2 kwama warriors', level=3, build=build, policy=policy, limit=90,
        story='A Dunmer spellsword with an iron longsword and a touch Fire spell fights two kwama warriors in an egg mine.')


def S06():
    heal = S('Restore Health 4/10s', E('restorehealth', 4, 10, 'self'))

    def build(mode, v=None):
        p = pc('Healer', 4, mode, 'imperial', ('wil', 'end', 'int'), prims=('restoration', 'bluntweapon'), secs=('medium',), weapon='iron mace', pieces=IRON, shield='iron_shield',
               extra_skills={'athletics': 35})
        return p, [[creature('bonewalker', 600 + 100 * i, 'Bonewalker %d' % (i + 1)) for i in range(2)]]

    def policy(mode, v=None):
        return rules(r_buff(heal, 'restorehealth', cond=lambda f, p: p.hp < p.maxhp * 0.6), r_melee())
    add(id=6, title='L4 Imperial healer vs 2 bonewalkers', level=4, build=build, policy=policy, limit=150,
        story='An Imperial healer with a mace and a Restore Health 4/10s spell works through two bonewalkers in a crypt.')


def S07():
    def build(mode, v=None):
        p = fighter(mode, 5, 'steel war axe', data.set_pieces('bonemold'), 'bonemold_shield', race='orc', wskill='axe', armor='medium', name='Barbarian')
        sl = [creature('ash_slave', 700, 'Ash Slave', ai=[(SPARK, chance_p(0.5))]), creature('bonewalker', 800, 'Bonewalker')]
        return p, [sl]
    add(id=7, title='L5 Orc barbarian vs an ash slave and a bonewalker', level=5, build=build, policy=MELEE, limit=120,
        story='An Orc barbarian charges a Sixth House ash slave, who answers with Spark, and a bonewalker.')


def S08():
    def build(mode, v=None):
        p = mage_pc(mode, 5, race='altmer', sign='atronach', name='Atronach Mage')
        m = npc('Telvanni Apprentice', 5, 'mage', race_mag=0.5, prims=('destruction', 'alteration'), ranged=True,
                ai=[(FIREBALL, None)], extra_skills={'destruction': 50})
        m.x = 700
        return p, [[m]]
    sp = fire(25)

    add(id=8, title='L5 Atronach mage vs Telvanni apprentice', level=5, build=build, tactics=mage_tactics(sp), limit=120,
        story='An Altmer under the Atronach sign tries to out-cast a Telvanni apprentice who throws Fireball. Spell Absorption refunds part of the damage.')


def S09():
    sp = summon('summonclannfear', 60)
    fb = fire(fmag(5))

    def build(mode, v=None):
        p = pc('Summoner', 5, mode, 'breton', ('int', 'wil'), prims=('conjuration',), secs=('destruction',), sign='mage', weapon='iron dagger',
               extra_skills={'shortblade': 25})
        return p, [[creature('kagouti', 700 + 100 * i, 'Kagouti %d' % (i + 1)) for i in range(3)]]

    def policy(mode, v=None):
        return rules(r_summon(sp), r_cast(fb), r_melee())
    add(id=9, title='L5 summoner vs 3-kagouti pack', level=5, build=build, policy=policy, limit=120,
        story='A Breton conjurer calls a clannfear and finishes the pack with Fire.')


def S10():
    add_duel(10, 5)


def S11():
    sp = fire(30)
    sh = shield_sp(20, 30)

    def build(mode, v=None):
        p = mage_pc(mode, 8)
        return p, [bandits(3, 3, 650)]
    add(id=11, title='L8 mage vs 3 bandits in a Balmora cave', level=8, build=build, limit=120,
        tactics=mage_tactics(sp, sh, alts=[('area Fire 20', fire(20, 1, 'target', 10, name='Fire 20 area 10ft'))]),
        story='A Breton mage in a Balmora cave faces three bandits. Single-target Fire 30, Shield 20 and an area Fire 20 are on the bar.')


def S12():
    def build(mode, v=None):
        p = fighter(mode, 8, 'steel longsword', STEEL, 'steel_shield', race='imperial', name='Knight')
        return p, [bandits(3, 3, 650)]
    add(id=12, title='L8 knight vs 3 bandits in a Balmora cave', level=8, build=build, policy=MELEE, limit=120,
        story='A steel-clad Imperial knight takes on the same three bandits.')


def S13():
    fs = S('Fire Shield 15/30s', E('fireshield', 15, 30, 'self'))

    def build(mode, v=None):
        p = pc('Crusader', 9, mode, 'imperial', ('str', 'wil', 'end'), prims=('bluntweapon', 'heavy'), secs=('destruction', 'restoration'), weapon='dwarven mace', pieces=ORCISH,
               shield='orcish_towershield', extra_skills={'destruction': 40})
        sl = [creature('ash_slave', 700 + 90 * i, 'Ash Slave %d' % (i + 1), ai=[(SPARK, chance_p(0.5))]) for i in range(2)]
        return p, [sl]

    def policy(mode, v=None):
        return rules(r_buff(fs, 'fireshield'), r_melee())
    add(id=13, title='L9 crusader with Fire Shield vs 2 ash slaves', level=9, build=build, policy=policy, limit=120,
        story='An Imperial crusader wears a Fire Shield and fights two ash slaves with a dwarven mace.')


def S14():
    def build(mode, v=None):
        p = archer(mode, 10, 'steel longbow', 'steel arrow', NETCH)
        g = npc('Telvanni Guard', 12, 'fighter', pieces=BONEMOLD, shield='bonemold_towershield', weapon='steel longsword', prims=('longblade', 'medium'),
                unaware=True, x=900)
        return p, [[g]]
    add(id=14, title='L10 stealth archer vs Telvanni guard', level=10, build=build, limit=120, sneak=True,
        policy=lambda mode, v=None: rules(r_shoot(), r_kite(300), r_melee()),
        story='A sneaking Bosmer archer shoots an unaware Telvanni guard from a ledge, then keeps shooting as it closes in.')


for fn in (S01, S02, S03, S04, S05, S06, S07, S08, S09, S10, S11, S12, S13, S14):
    fn()
