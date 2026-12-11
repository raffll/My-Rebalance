from scen_1 import *


def S15():
    add_duel(15, 10)


def S16():
    def build(mode, v=None):
        p = fighter(mode, 10, 'dwarven war axe', ORCISH, 'orcish_towershield', race='orc', wskill='axe', name='Orc Knight')
        return p, [[creature('centurion_steam', 700)]]
    add(id=16, title='L10 Orc knight vs Dwemer steam centurion', level=10, build=build, policy=MELEE, limit=120,
        story='An Orc knight with a dwarven war axe takes on a steam centurion in a Dwemer ruin.')


def S17():
    dh = dmgh(40)

    def build(mode, v=None):
        p = mage_pc(mode, 10)
        return p, [[creature('centurion_steam', 800)]]

    add(id=17, title='L10 mage vs Dwemer steam centurion (Damage Health)', level=10, build=build, tactics=mage_tactics(dh, shield_sp(20, 30)), limit=150,
        story='The centurion shrugs off elements, so the mage switches to Damage Health 40.')


def S18():
    fr = frost(40)
    ar = shock(40, name='Shock 40')

    def build(mode, v=None):
        p = mage_pc(mode, 10)
        en = [creature('centurion_spider', 700, 'Centurion Spider 1'), creature('centurion_spider', 780, 'Centurion Spider 2'),
              creature('centurion_sphere', 900, 'Centurion Sphere', extra_abil={'lightningshield': 3})]
        return p, [en]

    add(id=18, title='L10 mage vs 2 spiders + sphere in a Dwemer ruin', level=10, build=build, tactics=mage_tactics(fr, shield_sp(20, 30), extra=[r_cast(ar)]), limit=150,
        story='A mage uses Frost 40 on a mixed Dwemer group while the sphere wears a Shock Shield.')


def S19():
    refl = S('Reflect 40/30s', E('reflect', 40, 30, 'self'))
    sm = summon('summondremora', 60)
    fb = fire(40)

    def build(mode, v=None):
        p = pc('Conjurer', 10, mode, 'breton', ('int', 'wil'), prims=('conjuration',), secs=('destruction', 'illusion'), sign='mage', weapon='iron dagger', extra_skills={'shortblade': 30, 'mysticism': 55})
        m = npc('Telvanni Mage', 12, 'mage', race_mag=0.5, prims=('destruction', 'alteration'), ranged=True, extra_skills={'destruction': 65},
                ai=[(FLAMEBOLT, None), (LIGHTNING, None)], abil={'reflect': 25})
        m.x = 800
        return p, [[m]]

    def policy(mode, v=None):
        return rules(r_buff(refl, 'reflect', reserve=sm.cost(mode)), r_summon(sm), r_cast(fb), r_melee())
    add(id=19, title='L10 conjurer vs Telvanni mage wearing a reflect robe', level=10, build=build, policy=policy, limit=150,
        story='A conjurer summons a Dremora against a Telvanni mage with Reflect 25 and Flamebolt. The player also owns a Reflect 40 spell.')


def S20():
    dfa = drainf(450, 5)

    def build(mode, v=None):
        p = spellsword(mode, 10, 'dwarven war axe', BONEMOLD, 'bonemold_towershield', race='dunmer', wskill='axe', name='Battlemage')
        return p, [[creature('dremora', 800, shield=20)]]

    def policy(mode, v=None):
        return rules(r_cast(dfa, cond=lambda f, p, t: tgt_not_down(f, p, t) and not active_on(t, dfa), minchance=40), r_melee())
    add(id=20, title='L10 battlemage knockout + axe vs Dremora', level=10, build=build, policy=policy, limit=120,
        story='A Dunmer battlemage tries to knock a Dremora out with Drain Fatigue 450/5s and chops it down while it lies helpless.')


def S21():
    bur = burden(480, 10)

    def build(mode, v=None):
        p = archer(mode, 10, 'steel longbow', 'steel arrow', NETCH)
        return p, [[creature('kagouti', 700 + 70 * i, 'Kagouti %d' % (i + 1)) for i in range(4)]]

    def policy(mode, v=None):
        return rules(r_kite(380), r_cast(bur, cond=lambda f, p, t: not active_on(t, bur) and f.dist(p, t) < 900), r_shoot(), r_melee())
    add(id=21, title='L10 archer kiting a kagouti pack', level=10, build=build, policy=policy, limit=200,
        story='A Bosmer archer runs backwards and shoots four kagouti. A Burden spell is on the bar.')


def S22():
    fs = S('Fire Shield 20/30s', E('fireshield', 20, 30, 'self'))

    def build(mode, v=None):
        p = pc('Crusader', 10, mode, 'imperial', ('str', 'wil', 'end'), prims=('bluntweapon', 'heavy'), secs=('destruction', 'restoration'), weapon='dwarven mace', pieces=ORCISH,
               shield='orcish_towershield', extra_skills={'destruction': 45})
        cs = [npc('Cultist %d' % (i + 1), 8, 'fighter', pieces=CHITIN, weapon='steel war axe', prims=('axe', 'light'), x=700 + 80 * i) for i in range(2)]
        return p, [cs]

    def policy(mode, v=None):
        return rules(r_buff(fs, 'fireshield'), r_melee())
    add(id=22, title='L10 Fire Shield crusader vs 2 cultists', level=10, build=build, policy=policy, limit=150,
        story='A crusader in a Fire Shield stands in a doorway while two cultists hack at him.')


def S23():
    fb = fire(45)
    fa = S('Fortify Attack 30/30s', E('fortifyattack', 30, 30, 'self'))

    def build(mode, v=None):
        p = spellsword(mode, 12, 'dwarven war axe', BONEMOLD, 'bonemold_towershield', race='dunmer', wskill='axe')
        return p, [[creature('dremora', 800, shield=20)]]

    def policy(mode, v=None):
        return rules(r_buff(fa, 'fortifyattack', cond=lambda f, p: f.dist(p, f.nearest(p)) < 400), r_cast(fb, cond=lambda f, p, t: f.dist(p, t) > 250), r_melee())
    add(id=23, title='L12 spellsword vs Dremora in an Ashlands fort', level=12, build=build, policy=policy, limit=120,
        story='A Dunmer spellsword throws Fire 45, then closes with Fortify Attack and a dwarven war axe.')


def S24():
    bl = bound('boundlongsword', 60)
    fa = S('Fortify Attack 30/30s', E('fortifyattack', 30, 30, 'self'))
    sh = shield_sp(25, 30)

    def build(mode, v=None):
        p = pc('Battlemage', 12, mode, 'dunmer', ('str', 'int', 'wil', 'end'), prims=('conjuration', 'longblade'), secs=('medium', 'alteration'), sign='mage', pieces=BONEMOLD,
               shield='bonemold_towershield', extra_skills={'athletics': 45})
        return p, [[creature('clannfear', 800 + 90 * i, 'Clannfear %d' % (i + 1)) for i in range(2)]]

    def policy(mode, v=None):
        return rules(r_buff(bl, 'boundlongsword_active', cond=lambda f, p: p.bound is None), r_buff(sh, 'shield'), r_buff(fa, 'fortifyattack'), r_melee())
    add(id=24, title='L12 bound-weapon battlemage vs 2 clannfear', level=12, build=build, policy=policy, limit=150,
        story='A Dunmer battlemage summons a bound longsword, casts Shield and Fortify Attack, and fights two clannfear.')


def S25():
    drm = S('Drain Magicka 150/10s', E('drainmagicka', 150, 10, 'target'))
    sil = S('Silence 10s', E('silence', 1, 10, 'target'))

    def build(mode, v=None):
        p = pc('Nightblade', 12, mode, 'dunmer', ('agi', 'spd', 'int', 'wil'), prims=('shortblade', 'illusion'), secs=('light', 'mysticism'), sign='mage', weapon='glass dagger', pieces=data.set_pieces('chitin'),
               extra_skills={'athletics': 50})
        m = npc('Telvanni Mage', 12, 'mage', race_mag=0.5, prims=('destruction', 'alteration'), ranged=True, extra_skills={'destruction': 65}, ai=[(FLAMEBOLT, None), (SHOCKBALL, None)])
        m.x = 700
        return p, [[m]]

    def policy(mode, v=None):
        return rules(r_cast(drm, cond=lambda f, p, t: t.mag > 40 and t.silenced_until <= f.t, minchance=40), r_cast(sil, cond=lambda f, p, t: t.silenced_until <= f.t and t.mag > 40, minchance=40), r_melee())
    add(id=25, title='L12 nightblade vs Telvanni mage duel', level=12, build=build, policy=policy, limit=120,
        story='A Dunmer nightblade tries to empty a Telvanni mage with Drain Magicka or shut him up with Silence, then stabs him with a glass dagger.')


def S26():
    heal = S('Restore Health 8/10s', E('restorehealth', 8, 10, 'self'))

    def build(mode, v=None):
        p = pc('Healer', 12, mode, 'imperial', ('wil', 'end', 'int'), prims=('restoration', 'bluntweapon'), secs=('heavy', 'block'), weapon='dwarven mace', pieces=ORCISH,
               shield='orcish_towershield', extra_skills={'athletics': 45}, sign=None)
        en = [creature('ancestor_ghost', 700 + 80 * i, 'Ancestor Ghost %d' % (i + 1)) for i in range(3)] + [creature('bonewalker_greater', 900, 'Greater Bonewalker')]
        return p, [en]

    def policy(mode, v=None):
        return rules(r_buff(heal, 'restorehealth', cond=lambda f, p: p.hp < p.maxhp * 0.55), r_melee())
    add(id=26, title='L12 healer vs ghosts in an ancestral tomb', level=12, build=build, policy=policy, limit=150,
        story='An Imperial healer with a dwarven mace and Restore Health 8/10s clears three ancestor ghosts and a greater bonewalker.')


def crawl_stages(mode):
    s1 = [creature('bonewalker', 700, 'Bonewalker 1'), creature('bonewalker', 770, 'Bonewalker 2')]
    s2 = [creature('skeleton warrior', 700, 'Skeleton Warrior')]
    s3 = [creature('bonelord', 700, shield=20)]
    s4 = [creature('skeleton champion', 700)]
    s5 = [creature('dremora', 700, shield=20)]
    return [s1, s2, s3, s4, s5]


def between_crawl(p, mode, i):
    p.fat = p.maxfat
    return 'walks to the next chamber (30 s, no rest)'


def S27():
    fb = fire(45)
    dh = dmgh(45)
    sh = shield_sp(20, 30)

    def build(mode, v=None):
        p = mage_pc(mode, 12, potions={'restoremagicka_std': 4})
        return p, crawl_stages(mode)

    pots = [r_drink('restoremagicka_std', lambda f, p: p.mag < fb.cost(f.mode) and f.foes(p))]
    add(id=27, title='L12 mage dungeon crawl: 5 fights, one pool, 4 magicka potions', level=12, build=build, tactics=mage_tactics(fb, sh, pots=pots), limit=200, between=between_crawl, crawl=True,
        story='A Breton mage works through five tomb chambers in a row with Fire 45, Shield 20 and four Restore Magicka potions, no resting.')


def S28():
    def build(mode, v=None):
        p = fighter(mode, 12, 'dwarven war axe', ORCISH, 'orcish_towershield', race='orc', wskill='axe', name='Orc Knight', potions={'restorehealth_std': 4})
        return p, crawl_stages(mode)

    def policy(mode, v=None):
        return rules(r_drink('restorehealth_std', lambda f, p: p.hp < p.maxhp * 0.4 and f.foes(p)), r_melee())
    add(id=28, title='L12 fighter dungeon crawl: same 5 fights, 4 health potions', level=12, build=build, policy=policy, limit=200, between=between_crawl, crawl=True,
        story='An Orc knight walks through the same five chambers with four Restore Health potions.')


for fn in (S15, S16, S17, S18, S19, S20, S21, S22, S23, S24, S25, S26, S27, S28):
    fn()
