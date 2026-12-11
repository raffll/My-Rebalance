from scen_4 import *


def S57():
    fb = fire(fmag(20))
    area = fire(40, 1, 'target', 10, name='Fire 40 area 10ft')
    sa = summon('summongoldensaint', 60)
    base = mage_tactics(fb, shield_sp(30, 30), alts=[('Fire area', area), ('Damage Health', dmgh(fmag(20)))])

    def build(mode, v=None):
        return mage_pc(mode, 20, race='breton'), [ghouls(2, 600)]

    def tact(mode):
        return base(mode) + [('Golden Saint + Fire', rules(r_summon(sa), r_cast(fb), r_melee()))]
    add(id=57, title='L20 Breton archmage vs 2 ash ghouls', level=20, build=build, tactics=tact, limit=180,
        story='The same archmage as the three-ghoul fight, but only two ghouls follow him into the corridor.')


S57()
