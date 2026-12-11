import math
import data
from data import DB
from sim import Actor, Spell, E, from_creature, ability_map, gap

MAGIC_SCHOOLS = ('destruction', 'conjuration', 'alteration', 'illusion', 'mysticism', 'restoration')

RACE = {
    'breton': dict(mag=0.5, abil={'resistmagicka': 50}),
    'altmer': dict(mag=1.5, abil={'weaknesstomagicka': 50, 'weaknesstofire': 50, 'weaknesstofrost': 25, 'weaknesstoshock': 25}),
    'dunmer': dict(mag=0.0, abil={'resistfire': 75}),
    'nord': dict(mag=0.0, abil={'resistfrost': 100, 'resistshock': 50}),
    'orc': dict(mag=0.0, abil={'resistmagicka': 25}),
    'imperial': dict(mag=0.0, abil={}),
    'redguard': dict(mag=0.0, abil={'resistpoison': 75}),
    'bosmer': dict(mag=0.0, abil={}),
    'khajiit': dict(mag=0.0, abil={}),
    'argonian': dict(mag=0.0, abil={'resistpoison': 100}),
}


def mage_kit(level):
    if level < 8:
        return {'int': 0, 'maxmag': 0}
    if level < 15:
        return {'int': 10, 'maxmag': 0}
    if level < 25:
        return {'int': 20, 'maxmag': 5}
    if level < 35:
        return {'int': 30, 'maxmag': 10}
    return {'int': 40, 'maxmag': 15}


def prim(level):
    return min(100.0, 40 + 3 * level - 0.03 * level * level)


def attr_at(level, fav, base=45):
    return min(100.0, (base + 10 if fav else base) + (2.0 if fav else 0.8) * level)


def pc(name, level, mode, race, fav, prims=(), secs=(), terts=(), sign=None, pieces=(), shield=None, weapon=None, ammo=None, potions=None,
       extra_skills=None, extra_attrs=None, weight_extra=15.0):
    attrs = {}
    for k in ('str', 'int', 'wil', 'agi', 'spd', 'end', 'luck'):
        attrs[k] = attr_at(level, k in fav) if k != 'luck' else 50.0
    if extra_attrs:
        attrs.update(extra_attrs)
    kit = mage_kit(level) if 'int' in fav else {'int': 0, 'maxmag': 0}
    attrs['int'] += kit['int']
    skills = {}
    p = prim(level)
    for s in prims:
        skills[s] = p
    for s in secs:
        skills[s] = p - 8
    for s in terts:
        skills[s] = p - 22
    if extra_skills:
        skills.update(extra_skills)
    skills.setdefault('athletics', 30 + level)
    skills.setdefault('unarmored', 10 + level * 0.8)
    for sk in ('destruction', 'alteration', 'restoration', 'conjuration', 'illusion', 'mysticism', 'longblade', 'axe', 'bluntweapon', 'shortblade', 'spear', 'marksman', 'handtohand', 'light', 'medium', 'heavy', 'block'):
        skills.setdefault(sk, 10 + level * 0.8)
    profile = data.profile(mode)
    mult = profile['health_mult']
    end = attrs['end']
    hp = math.floor((attrs['str'] + end) / 2 + (level - 1) * end * mult)
    rr = RACE[race]
    mm = 1.0 + rr['mag']
    abil = dict(rr['abil'])
    if sign == 'mage':
        mm += profile['mage_sign']
    elif sign == 'atronach':
        mm += 2.0
        abil['spellabsorption'] = profile['atronach_absorb']
    mag = attrs['int'] * (mm + 0.1 * kit['maxmag'])
    ar, wgt = data.armor_rating(list(pieces) + ([shield] if shield else []), skills)
    w = data.weapon(weapon) if weapon else None
    am = None
    if ammo:
        aw = DB['weapons'][ammo]
        am = {'min': aw['chop_min'], 'max': aw['chop_max'], 'flags': aw['flags']}
    carry = wgt + (w['weight'] if w else 0) + weight_extra
    a = Actor(name, 'p', level, attrs, skills, hp=hp, mag=mag, ar=ar, weapon=w, ammo=am, abil=abil, carry=carry)
    a.potions = dict(potions or {})
    a.race = race
    a.armor_parts = data.armor_parts(list(pieces) + ([shield] if shield else []))
    a.caster = any(s in MAGIC_SCHOOLS for s in prims)
    a.flee_base = 30
    a.kit = kit
    a.pieces = list(pieces) + ([shield] if shield else [])
    return a


NPC_HP_MULT = {'fighter': 6, 'thief': 4, 'mage': 3, 'archer': 5}


def npc(name, level, kind, mode=None, race_mag=0.0, pieces=(), shield=None, weapon=None, ammo=None, prims=(), extra_attrs=None, ai=None, abil=None, x=800.0,
        extra_skills=None, unaware=False, ranged=False, spells_fixed=None, carry=None, atk_time=None):
    fav = {'fighter': ('str', 'end', 'agi'), 'thief': ('agi', 'spd', 'str'), 'mage': ('int', 'wil', 'end'), 'archer': ('agi', 'str', 'spd')}[kind]
    attrs = {}
    for k in ('str', 'int', 'wil', 'agi', 'spd', 'end', 'luck'):
        attrs[k] = attr_at(level, k in fav, 40) if k != 'luck' else 50.0
    if extra_attrs:
        attrs.update(extra_attrs)
    p = prim(level)
    skills = {s: p for s in prims}
    if extra_skills:
        skills.update(extra_skills)
    for sk in ('destruction', 'alteration', 'restoration', 'conjuration', 'illusion', 'mysticism', 'longblade', 'axe', 'bluntweapon', 'shortblade', 'spear', 'marksman', 'handtohand', 'light', 'medium', 'heavy', 'block'):
        skills.setdefault(sk, 10 + level * 0.8)
    skills.setdefault('unarmored', 10 + level * 0.8)
    hp = math.floor((attrs['str'] + attrs['end']) / 2) + NPC_HP_MULT[kind] * (level - 1)
    mag = attrs['int'] * (1 + race_mag)
    ar, wgt = data.armor_rating(list(pieces) + ([shield] if shield else []), skills)
    w = data.weapon(weapon) if weapon else None
    am = None
    if ammo:
        aw = DB['weapons'][ammo]
        am = {'min': aw['chop_min'], 'max': aw['chop_max'], 'flags': aw['flags']}
    c = carry if carry is not None else wgt + (w['weight'] if w else 0) + 30
    a = Actor(name, 'e', level, attrs, skills, hp=hp, mag=mag, ar=ar, weapon=w, ammo=am, abil=abil, carry=c, ai=ai, x=x, ranged=ranged, unaware=unaware, atk_time=atk_time)
    a.kind = kind
    return a


def creature(rid, x=800.0, name=None, ai=None, extra_abil=None, shield=0, regen=0.0, carry=0.0):
    a = from_creature(rid, 'e', x, name, ai, carry)
    if extra_abil:
        for k, v in extra_abil.items():
            a.perm[k] = a.perm.get(k, 0) + v
    if shield:
        a.perm['shield'] = shield
    if 'restorehealth' in a.perm:
        a.hp_regen = a.perm['restorehealth'] * 0.6
        a.perm.pop('restorehealth')
    if regen:
        a.hp_regen = regen
    return a


def record_spell(sid):
    r = DB['spells'][sid]
    effs = []
    rngmap = {'OnSelf': 'self', 'OnTouch': 'touch', 'OnTarget': 'target'}
    for e in r['effects']:
        effs.append(E(e['magic_effect'].lower(), e['min_magnitude'], max(e['duration'], 0), rngmap[e['range']], e['area'], mag2=e['max_magnitude']))
    auto = 'AUTO' in r['flags']
    return Spell(r['name'], effs, 'game', None if auto else r['cost'])


def S(name, *effs, method='player'):
    return Spell(name, list(effs), method)


def fire(mag, dur=1, rng='target', area=0, name=None):
    return S(name or 'Fire %d' % mag, E('firedamage', mag, dur, rng, area))


def frost(mag, dur=1, rng='target', area=0, name=None):
    return S(name or 'Frost %d' % mag, E('frostdamage', mag, dur, rng, area))


def shock(mag, dur=1, rng='target', area=0, name=None):
    return S(name or 'Shock %d' % mag, E('shockdamage', mag, dur, rng, area))


def dmgh(mag, dur=1, rng='target', name=None):
    return S(name or 'Damage Health %d' % mag, E('damagehealth', mag, dur, rng))


def drainh(mag, dur=1, name=None):
    return S(name or 'Drain Health %d' % mag, E('drainhealth', mag, dur, 'target'))


def drainf(mag, dur=5, name=None):
    return S(name or 'Drain Fatigue %d/%ds' % (mag, dur), E('drainfatigue', mag, dur, 'target'))


def burden(mag, dur=10):
    return S('Burden %d/%ds' % (mag, dur), E('burden', mag, dur, 'target'))


def shield_sp(mag, dur=30):
    return S('Shield %d/%ds' % (mag, dur), E('shield', mag, dur, 'self'))


def summon(eid, dur=60, name=None):
    return S(name or ('Summon %s %ds' % (eid[6:].title(), dur)), E(eid, 1, dur, 'self'))


def bound(eid, dur=60, name=None):
    return S(name or ('%s %ds' % (eid.title(), dur)), E(eid, 1, dur, 'self'))


def act_ready(p):
    return p.act is None


def active_on(t, spell):
    return any(e.get('spell') == spell.name for e in t.effects)


def potion(effect, mag, dur):
    return E(effect, mag, dur, 'self')


POTIONS = {
    'restoremagicka_std': {'van': potion('restoremagicka', 10, 5), 'r3': potion('restoremagicka', 4, 12)},
    'restorehealth_std': {'van': potion('restorehealth', 10, 5), 'r3': potion('restorehealth', 4, 12)},
    'restorehealth_quality': {'van': potion('restorehealth', 20, 5), 'r3': potion('restorehealth', 6, 18)},
    'restoremagicka_quality': {'van': potion('restoremagicka', 20, 5), 'r3': potion('restoremagicka', 6, 18)},
}


def rules(*rs):
    def pol(f, p):
        for r in rs:
            if r(f, p):
                return True
        return False
    return pol


def tgt_of(f, p, pick):
    foes = f.foes(p)
    if not foes:
        return None
    if pick in ('smart', 'up'):
        down = [b for b in foes if b.fat < 0 or b.paralyzed_until > f.t]
        up = [b for b in foes if b not in down]
        if pick == 'smart' and down:
            return min(down, key=lambda b: gap(b, p))
        pool = up if pick == 'up' else foes
        if not pool:
            return None
        near = [b for b in pool if gap(b, p) <= 150]
        if pick == 'smart' and near:
            return min(near, key=lambda b: b.hp)
        return min(pool, key=lambda b: gap(b, p))
    if pick in ('smart', 'up'):
        down = [b for b in foes if b.fat < 0 or b.paralyzed_until > f.t]
        up = [b for b in foes if b not in down]
        if pick == 'smart' and down:
            return min(down, key=lambda b: gap(b, p))
        pool = up if pick == 'up' else foes
        if not pool:
            return None
        near = [b for b in pool if gap(b, p) <= 150]
        if pick == 'smart' and near:
            return min(near, key=lambda b: b.hp)
        return min(pool, key=lambda b: gap(b, p))
    if pick == 'weakest':
        return min(foes, key=lambda b: b.hp)
    if pick == 'strongest':
        return max(foes, key=lambda b: b.hp)
    return min(foes, key=lambda b: gap(b, p))


def r_cast(sp, cond=None, pick='nearest', reserve=0, minchance=40, maxrange=3500):
    def r(f, p):
        t = tgt_of(f, p, pick)
        if t is None:
            return False
        cost = sp.cost(f.mode)
        if p.mag - cost < reserve or p.mag < cost:
            return False
        if f.cast_chance(p, sp) < minchance:
            return False
        if sp.hostile() and gap(t, p) > maxrange:
            return False
        if cond and not cond(f, p, t):
            return False
        f.start_spell(p, sp, t if sp.hostile() else p)
        return True
    return r


def area_radius(sp):
    return max(e['area'] for e in sp.effects) * data.UNITS_PER_FOOT


def r_cast_area(sp, min_hits=2, minchance=40, maxrange=3500, cond=None):
    radius = area_radius(sp)

    def r(f, p):
        foes = f.foes(p)
        if not foes or p.mag < sp.cost(f.mode) or f.cast_chance(p, sp) < minchance:
            return False
        best = None
        for t in foes:
            if gap(t, p) > maxrange:
                continue
            if cond and not cond(f, p, t):
                continue
            key = (sum(1 for b in foes if gap(b, t) <= radius), -gap(t, p))
            if best is None or key > best[0]:
                best = (key, t)
        if best is None or best[0][0] < min_hits:
            return False
        f.start_spell(p, sp, best[1])
        return True
    return r


def r_buff(sp, key=None, cond=None, reserve=0):
    def r(f, p):
        if not f.foes(p):
            return False
        if key:
            if p.mag_of(key) > 0:
                return False
        if p.mag < sp.cost(f.mode) + reserve:
            return False
        if f.cast_chance(p, sp) < 70:
            return False
        if cond and not cond(f, p):
            return False
        f.start_spell(p, sp, p)
        return True
    return r


def r_summon(sp, maxcount=1):
    def r(f, p):
        if not f.foes(p):
            return False
        n = len([a for a in f.actors if a.summoned and not a.dead and a.team == 'p'])
        if n >= maxcount:
            return False
        if p.mag < sp.cost(f.mode) or f.cast_chance(p, sp) < 50:
            return False
        f.start_spell(p, sp, p)
        return True
    return r


def r_melee(approach=True, pick='smart'):
    def r(f, p):
        t = tgt_of(f, p, pick)
        if t is None:
            return False
        if gap(t, p) > f.reach(p):
            if not approach:
                return False
            f.move_toward(p, t)
            return True
        f.act_melee(p, t)
        return True
    return r


def r_shoot(maxdist=2800, pick='nearest'):
    def r(f, p):
        t = tgt_of(f, p, pick)
        if t is None or not p.weapon or not p.weapon.get('range'):
            return False
        if gap(t, p) > maxdist:
            return False
        f.act_shoot(p, t)
        return True
    return r


def r_kite(mindist=450, cond=None):
    def r(f, p):
        t = tgt_of(f, p, 'nearest')
        if t is None:
            return False
        if gap(t, p) >= mindist:
            return False
        if cond and not cond(f, p, t):
            return False
        return f.move_away(p, t)
    return r


def r_drink(name, cond, key='potions'):
    def r(f, p):
        if p.potions.get(name, 0) <= 0:
            return False
        if not cond(f, p):
            return False
        if p.mag_of(POTIONS[name]['van']['id']) > 0:
            return False
        p.potions[name] -= 1
        p.drank += 1
        f.act_drink(p, POTIONS[name][f.profile['potions']])
        return True
    return r


MANA_POTION = 'restoremagicka_std'
MANA_POTION_SUPPLY = 6
MANA_POTION_THRESHOLD = 0.3
MANA_RATE_LIMIT = 8.0


def r_drink_mana():
    def r(f, p):
        if p.potions.get(MANA_POTION, 0) <= 0 or not f.foes(p):
            return False
        if p.mag >= p.maxmag * MANA_POTION_THRESHOLD:
            return False
        if p.mag_of('restoremagicka') >= MANA_RATE_LIMIT:
            return False
        p.potions[MANA_POTION] -= 1
        p.drank += 1
        f.act_drink(p, POTIONS[MANA_POTION][f.profile['potions']])
        return True
    return r


def with_mana_potions(policy):
    drink = r_drink_mana()

    def pol(f, p):
        if drink(f, p):
            return True
        return policy(f, p)
    return pol


def r_wait():
    def r(f, p):
        return True
    return r


def hp_below(frac):
    return lambda f, p: p.hp < p.maxhp * frac


def mag_below(frac):
    return lambda f, p: p.mag < p.maxmag * frac


def tgt_not_down(f, p, t):
    return t.fat >= 0 and t.paralyzed_until <= f.t


def eff_missing(sp):
    return lambda f, p, t: not active_on(t, sp)
