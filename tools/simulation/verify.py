import sys
sys.dont_write_bytecode = True
import data, math, os, re
from chars import *
from sim import Fight, E, Spell

def cost(sp, mode):
    return sp.cost(mode)

checks = []
def chk(name, got, want, tol=1.0):
    ok = abs(got - want) <= tol
    checks.append(ok)
    print(('OK  ' if ok else 'FAIL'), name, 'got', round(got, 2), 'want', want)

print('--- spell costs vs prior report (4.5 / 4.7) ---')
chk('Fire 40 target 1s vanilla', fire(40).cost('vanilla'), 30)
chk('Fire 40 target 1s R3', fire(40).cost('r3'), 48)
chk('Drain Fatigue 425/5s vanilla', drainf(425, 5).cost('vanilla'), 383)
chk('Drain Fatigue 425/5s R3', drainf(425, 5).cost('r3'), 38)
chk('Drain Health 165 vanilla', drainh(165).cost('vanilla'), 99)
chk('Shield 30/30s self vanilla', shield_sp(30, 30).cost('vanilla'), 93)
chk('Shield 30/30s self R3', shield_sp(30, 30).cost('r3'), 47)
chk('Reflect 50/30s vanilla', S('r', E('reflect', 50, 30, 'self')).cost('vanilla'), 775)
chk('Reflect 50/30s R3', S('r', E('reflect', 50, 30, 'self')).cost('r3'), 194)
chk('Burden 300/10s vanilla', burden(300, 10).cost('vanilla'), 248)
chk('Burden 300/10s R3', burden(300, 10).cost('r3'), 25)
chk('Summon Dremora 60s', summon('summondremora', 60).cost('vanilla'), 86)
chk('Fortify Long Blade 30/30 vanilla', S('f', E('fortifylongblade', 30, 30, 'self')).cost('vanilla'), 47)
chk('Fortify Long Blade 30/30 R3', S('f', E('fortifylongblade', 30, 30, 'self')).cost('r3'), 186)
chk('Bound Longsword 60s', bound('boundlongsword', 60).cost('vanilla'), 6)
print('--- bought autocalc spell (GameSpell) vs 4.9 ---')
chk('Fireball autocalc vanilla', record_spell('fireball').cost('vanilla'), 5)
chk('Fireball autocalc R3', record_spell('fireball').cost('r3'), 8)
chk('Flamebolt autocalc vanilla', record_spell('flamebolt').cost('vanilla'), 24)
chk('Flamebolt autocalc R3', record_spell('flamebolt').cost('r3'), 39)
print('--- characters vs prior 4.2 ---')
f10 = pc('F10', 10, 'vanilla', 'orc', ('str', 'end', 'agi'), prims=('axe',), pieces=data.set_pieces('orcish'), shield='orcish_towershield', weapon='dwarven war axe', secs=('heavy',), extra_attrs={'str': 85, 'end': 75, 'agi': 55, 'wil': 45, 'int': 35})
print('F10 hp vanilla', f10.maxhp, 'want 148; AR', round(f10.ar, 1), 'prior 46; fat', f10.maxfat)
f10r = pc('F10', 10, 'r3', 'orc', ('str', 'end', 'agi'), prims=('axe',), pieces=data.set_pieces('orcish'), shield='orcish_towershield', weapon='dwarven war axe', secs=('heavy',), extra_attrs={'str': 85, 'end': 75, 'agi': 55, 'wil': 45, 'int': 35})
print('F10 hp R3', f10r.maxhp, 'want 114')
m10 = pc('M10', 10, 'vanilla', 'breton', ('int', 'wil'), prims=('destruction',), sign='mage', extra_attrs={'str': 35, 'end': 45, 'agi': 45, 'wil': 70, 'int': 90})
m10r = pc('M10', 10, 'r3', 'breton', ('int', 'wil'), prims=('destruction',), sign='mage', extra_attrs={'str': 35, 'end': 45, 'agi': 45, 'wil': 70, 'int': 90})
print('M10 hp', m10.maxhp, m10r.maxhp, 'want 80/60; magicka', m10.maxmag, m10r.maxmag, 'want 180/225')
print('--- cast chance (M10, destruction 70, wil 70, luck 50) ---')
m10.skills['destruction'] = 70
m10r.skills['destruction'] = 70
for sp, w1, w2 in ((fire(40), 100, 100), (drainh(165), 75, 75), (drainh(185), 60, 60)):
    f = Fight('vanilla', [m10], 1)
    fr = Fight('r3', [m10r], 1)
    print(sp.name, 'cost', sp.cost('vanilla'), sp.cost('r3'), 'chance', round(f.cast_chance(m10, sp)), round(fr.cast_chance(m10r, sp)), 'prior', w1)
print('--- hit chance / armor ---')
print('armor reduction hit 30 vs AR46:', round(30 * max(30 / (30 + 46), 0.25), 1), 'prior 11.8')
print('--- area cost (calcEffectCost, area term 0.05 x area x base cost) ---')
def independent_cost(mag, base, dur, area, min_area, offset, target):
    effect = 0.5 * (mag + mag) * 0.1 * base * (offset + dur) + 0.05 * max(min_area, area) * base
    return effect * 0.5 * (1.5 if target else 1.0)
chk('Fire 40 area 10ft vanilla', fire(40, 1, 'target', 10).cost('vanilla'), round(independent_cost(40, 5, 1, 10, 1, 1, True)))
chk('Fire 40 area 10ft R3 costs', fire(40, 1, 'target', 10).cost('r3costs'), round(independent_cost(40, 8, 1, 10, 1, 1, True)))
chk('Fire 100 area 20ft vanilla', fire(100, 1, 'target', 20).cost('vanilla'), round(independent_cost(100, 5, 1, 20, 1, 1, True)))
chk('Fire 100 area 20ft R3', fire(100, 1, 'target', 20).cost('r3'), round(independent_cost(100, 8, 1, 20, 1, 1, True)))
chk('area 10ft adds to the cost', fire(40, 1, 'target', 10).cost('vanilla') - fire(40).cost('vanilla'), 2, 1.5)
chk('area 20ft adds to the cost', fire(40, 1, 'target', 20).cost('vanilla') - fire(40).cost('vanilla'), 4, 1.5)
chk('autocalc spell uses no minimum area', Spell('x', [E('firedamage', 40, 1, 'target', 0)], 'game').cost('vanilla'), round(independent_cost(40, 5, 1, 0, 0, 0, True)))
chk('area radius in units per foot', data.UNITS_PER_FOOT, 22)
print('--- modes ---')
chk('r3costs keeps vanilla health gain', data.profile('r3costs')['health_mult'], 0.1, 1e-9)
chk('r3costs keeps vanilla Mage sign', data.profile('r3costs')['mage_sign'], 0.5, 1e-9)
chk('r3costs keeps vanilla walk speed', data.profile('r3costs')['speed_mult'], 1.0, 1e-9)
chk('r3 health gain', data.profile('r3')['health_mult'], 0.05, 1e-9)
chk('r3costs Fire 40 cost', fire(40).cost('r3costs'), 48)
print('--- potion ticks (Standard tier restore magicka) ---')
tiers = open(os.path.join(data.MOD_DIR, 'scripts', 'R3PotionsLua', 'tiers.lua'), encoding='utf-8').read()
row = re.search(r'\[5\]\s*=\s*\{((?:\s*\{[^}]*\},?)+)', tiers).group(1)
pairs = re.findall(r'\{\s*(\d+),\s*(\d+)\s*\}', row)
chk('Standard tier column 5 magnitude', int(pairs[2][0]), 4)
chk('Standard tier column 5 duration', int(pairs[2][1]), 12)
for mode, want in (('vanilla', 50), ('r3costs', 50), ('r3', 48)):
    mage_actor = pc('P', 10, mode, 'breton', ('int', 'wil'), prims=('destruction',), sign='mage')
    mage_actor.mag = 0.0
    fight = Fight(mode, [mage_actor, creature('kagouti', 900)], 1)
    fight.apply_effect(mage_actor, mage_actor, None, POTIONS['restoremagicka_std'][fight.profile['potions']], 100, True)
    for _ in range(int(14 / 0.1)):
        fight.step_effects()
    chk('Restore Magicka Standard total in %s' % mode, mage_actor.mag, want, 0.6)
print('--- engine effects ---')
caster = pc('C', 20, 'vanilla', 'breton', ('int', 'wil'), prims=('destruction',), sign='mage')
pack = [creature('kagouti', 900, 'K%d' % i) for i in range(3)]
pack[0].x, pack[0].y, pack[1].x, pack[1].y, pack[2].x, pack[2].y = 900, 0, 900, 150, 900, 400
fight = Fight('vanilla', [caster] + pack, 1)
area_spell = fire(40, 1, 'target', 10)
hp_before = [a.hp for a in pack]
fight.finish_cast(caster, area_spell, pack[0], caster.mag)
fight.t = 5.0
fight.resolve_pending()
for _ in range(15):
    fight.step_effects()
hit = [a.hp < before for a, before in zip(pack, hp_before)]
chk('area hits enemies within 220 units, not the one at 400', sum(hit), 2, 0)
chk('area never hits the caster', caster.hp, caster.start_hp, 0)
fight_actor = pc('F', 20, 'vanilla', 'nord', ('str', 'end', 'agi'), prims=('longblade', 'heavy'), weapon='steel longsword', pieces=data.set_pieces('iron'))
hold = Fight('vanilla', [caster, fight_actor], 1)
fight_actor.team = 'e'
hold.apply_effect(caster, fight_actor, None, E('damageattribute', 10, 3, 'target', attr='str'), 100, True)
for _ in range(31):
    hold.step_effects()
chk('Damage Strength 10 per second for 3 s', fight_actor.attr_dmg.get('str', 0), 30, 1.0)
parts_total = fight_actor.armor_rating()
chk('armor rating from piece conditions equals the build value', parts_total, fight_actor.ar, 0.01)
fight_actor.skills['heavy'] = 60.0
before_drain = fight_actor.armor_rating()
fight_actor.skill_dmg['heavy'] = 30.0
chk('armor skill drain lowers the armor rating', before_drain - fight_actor.armor_rating() > 5, True)
fight.apply_control(pack[0], 'calmhumanoid', 30, 10)
chk('Calm Humanoid does nothing to a creature', pack[0].calm_until, 0, 0)
fight.apply_control(pack[0], 'calmcreature', 30, 10)
chk('Calm Creature calms a creature for its duration', pack[0].calm_until > fight.t, True)
print('all ok:', all(checks))
