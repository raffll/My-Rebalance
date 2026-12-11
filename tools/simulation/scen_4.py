from scen_3 import *


FROST_STORM = record_spell('frost storm')


def fandril(x):
    return creature('dagoth fandril', x, ai=[(PARALYSIS, lambda f, a, t: f.dist(a, t) < 170 and t.paralyzed_until <= f.t), (FIRE_STORM, chance_p(0.25)), (FROST_STORM, chance_p(0.25)), (SHOCKBALL, chance_p(0.25))])


def S38():
    add_duel(38, 20)


def S41():
    def build(mode, v=None):
        p = fighter(mode, 30, 'daedric war axe', DAEDRIC, 'daedric_towershield', race='nord', wskill='axe', name='Nord Champion')
        s = creature('golden saint', 800, extra_abil={'lightningshield': 3})
        return p, [[s]]
    add(id=41, title='L30 Nord champion vs Golden Saint', level=30, build=build, policy=MELEE, limit=150,
        story='A Nord champion in daedric armor takes on a Golden Saint wearing a Shock Shield.')


def S42():
    fb = fire(fmag(30))

    def build(mode, v=None):
        p = mage_pc(mode, 30, race='altmer')
        return p, [[creature('golden saint', 1000, extra_abil={'lightningshield': 3})]]
    add(id=42, title='L30 Altmer archmage vs Golden Saint', level=30, build=build,
        tactics=mage_tactics(fb, shield_sp(40, 30), alts=[('Damage Health', dmgh(fmag(30))), ('Poison', S('Poison 100', E('poison', 100, 1, 'target'))), ('Fire DoT 4s', fire(60, 4))]), limit=180,
        story='An Altmer archmage meets a Golden Saint, which resists fire, frost and shock by 50 and reflects 20 percent of spells.')


def S43():
    def build(mode, v=None):
        p = fighter(mode, 30, 'daedric war axe', DAEDRIC, 'daedric_towershield', race='nord', wskill='axe', name='Nord Champion')
        return p, [[fandril(900)]]
    add(id=43, title='L30 Nord champion vs Dagoth Fandril', level=30, build=build, policy=MELEE, limit=150,
        story='A Nord champion fights the ash vampire Dagoth Fandril, who throws Fire Storm, Frost Storm and Shockball and paralyzes with a touch.')


def S44():
    fb = fire(fmag(30))

    def build(mode, v=None):
        p = mage_pc(mode, 30, race='breton')
        return p, [[fandril(1000)]]
    add(id=44, title='L30 Breton archmage vs Dagoth Fandril', level=30, build=build,
        tactics=mage_tactics(fb, shield_sp(40, 30), alts=[('Damage Health', dmgh(fmag(30))), ('Fire DoT 4s', fire(60, 4))]), limit=180,
        story='A Breton archmage (Resist Magicka 50) trades spells with the ash vampire Dagoth Fandril, who has 280 health and 340 magicka.')


def S45():
    bl = bound('boundlongsword', 60)
    fa = S('Fortify Attack 40/30s', E('fortifyattack', 40, 30, 'self'))
    sh = shield_sp(40, 30)

    def build(mode, v=None):
        p = pc('Battlemage', 30, mode, 'dunmer', ('str', 'int', 'wil', 'end'), prims=('conjuration', 'longblade'), secs=('medium', 'alteration'), sign='mage', pieces=data.set_pieces('ebony'),
               shield='ebony_shield', extra_skills={'athletics': 70, 'heavy': 95})
        l = creature('lich', 900, ai=[(DIRE_SHOCK, chance_p(0.5))])
        return p, [[l]]

    def policy(mode, v=None):
        return rules(r_buff(bl, 'bound_active', cond=lambda f, p: p.bound is None), r_buff(sh, 'shield'), r_buff(fa, 'fortifyattack'), r_melee())
    add(id=45, title='L30 bound-weapon battlemage vs Lich', level=30, build=build, policy=policy, limit=180,
        story='A Dunmer battlemage (fire resistant) with a bound longsword and Shield faces a lich that throws Dire Shockball.')


def S46():
    sa = summon('summongoldensaint', 60)
    fb = fire(fmag(30))

    def build(mode, v=None):
        p = pc('Summoner', 30, mode, 'breton', ('int', 'wil'), prims=('conjuration',), secs=('destruction', 'mysticism'), sign='mage', weapon='iron dagger', extra_skills={'shortblade': 50})
        l = creature('lich', 900, ai=[(DIRE_SHOCK, chance_p(0.5))])
        return p, [[l]]

    def tact(mode):
        return [('Golden Saint + Fire', rules(r_summon(sa), r_cast(fb), r_melee())), ('Fire only', rules(r_cast(fb), r_melee()))]
    add(id=46, title='L30 summoner vs Lich', level=30, build=build, tactics=tact, limit=180,
        story='A Breton summoner sends a Golden Saint at a lich and adds Fire 100.')


def S47():
    add_duel(47, 30)


def S48():
    dfa = drainf(430, 5)
    dh = drainh(250)
    bur = burden(500, 10)

    def build(mode, v=None):
        p = pc('Nightblade', 20, mode, 'dunmer', ('agi', 'spd', 'int', 'wil'), prims=('shortblade', 'illusion'), secs=('light', 'mysticism', 'destruction'), sign='mage', weapon='glass dagger', pieces=GLASS,
               extra_skills={'athletics': 60})
        return p, [[creature('dremora', 800, shield=20)]]

    def tact(mode):
        base = rules(r_melee())
        ko = rules(r_cast(dfa, cond=lambda f, p, t: tgt_not_down(f, p, t) and not active_on(t, dfa), minchance=40, pick='nearest'), r_melee())
        return [('dagger only', base), ('Drain Fatigue knockout', ko)]
    add(id=48, title='L20 nightblade knockout + dagger vs Dremora', level=20, build=build, tactics=tact, limit=180,
        story='A Dunmer nightblade tries to knock a Dremora out with Drain Fatigue 430/5s and stab it with a glass dagger.')


def S49():
    fb = fire(100)
    dh = dmgh(100)

    def build(mode, v=None):
        p = mage_pc(mode, 40, race='altmer')
        return p, [[creature('fabricant_hulking', 1000)]]
    add(id=49, title='L40 Altmer archmage vs hulking fabricant', level=40, build=build,
        tactics=mage_tactics(fb, shield_sp(50, 30), alts=[('Damage Health', dh), ('Fire DoT 4s', fire(70, 4))]), limit=200,
        story='An Altmer archmage kites a slow hulking fabricant that has 500 health, regenerates and resists shock.')


def S50():
    def build(mode, v=None):
        p = fighter(mode, 40, 'daedric claymore', DAEDRIC, None, race='orc', wskill='longblade', name='Orc Champion')
        return p, [[creature('fabricant_hulking', 900)]]
    add(id=50, title='L40 fighter vs hulking fabricant', level=40, build=build, policy=MELEE, limit=200,
        story='An Orc champion with a daedric claymore walks up to the same fabricant.')


def duels_extra():
    add_duel(51, 5, 300)
    add_duel(52, 10, 300)
    add_duel(53, 20, 300)
    add_duel(54, 30, 300)
    add_duel(55, 40, 1200)
    add_duel(56, 40, 300)


for fn in (S38, S41, S42, S43, S44, S45, S46, S47, S48, S49, S50, duels_extra):
    fn()
