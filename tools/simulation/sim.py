import random, math
import data
from data import DB

DT = 0.1
CAST_TIME = 1.0
EL = {'firedamage': 'resistfire', 'frostdamage': 'resistfrost', 'shockdamage': 'resistshock', 'poison': 'resistpoison'}
MAGIC_RES = {'damagehealth', 'drainhealth', 'absorbhealth', 'drainfatigue', 'damagefatigue', 'absorbfatigue', 'drainmagicka', 'damagemagicka', 'burden', 'sound', 'silence', 'drainattribute', 'damageattribute', 'blind', 'weaknesstofire', 'weaknesstofrost', 'weaknesstoshock', 'weaknesstopoison', 'weaknesstomagicka', 'drainskill', 'damageskill', 'weaknesstonormalweapons', 'absorbattribute', 'absorbskill', 'absorbmagicka', 'calmhumanoid', 'calmcreature', 'frenzyhumanoid', 'frenzycreature', 'demoralizehumanoid', 'demoralizecreature'}
CONTROL = {'calmhumanoid', 'calmcreature', 'frenzyhumanoid', 'frenzycreature', 'demoralizehumanoid', 'demoralizecreature'}
TICK_ATTRIBUTE = {'damageattribute'}
TICK_SKILL = {'damageskill'}
DISINTEGRATE_SLOTS = ('Shield', 'Cuirass', 'LPauldron', 'RPauldron', 'LGauntlet', 'RGauntlet', 'Helmet', 'Greaves', 'Boots')
HARMFUL = set(EL) | MAGIC_RES | {'paralyze', 'disintegratearmor', 'disintegrateweapon'} - CONTROL
HEALTH_DOT = {'firedamage', 'frostdamage', 'shockdamage', 'poison', 'damagehealth', 'absorbhealth'}
ONCE = {'drainhealth', 'drainfatigue', 'drainmagicka', 'drainattribute', 'drainskill', 'absorbattribute', 'absorbskill'}
SKILL_OF_WEAPON = {'LongBladeOneHand': 'longblade', 'LongBladeTwoHand': 'longblade', 'BluntOneHand': 'bluntweapon', 'BluntTwoClose': 'bluntweapon', 'BluntTwoWide': 'bluntweapon', 'ShortBladeOneHand': 'shortblade', 'AxeOneHand': 'axe', 'AxeTwoHand': 'axe', 'SpearTwoWide': 'spear', 'MarksmanBow': 'marksman', 'MarksmanCrossbow': 'marksman', 'MarksmanThrown': 'marksman'}
SUMMON = {'summondremora': 'dremora_summon', 'summongoldensaint': 'golden saint_summon', 'summondaedroth': 'daedroth_summon', 'summonclannfear': 'clannfear_summon', 'summonscamp': 'scamp_summon', 'summonflameatronach': 'atronach_flame_summon', 'summonfrostatronach': 'atronach_frost_summon', 'summonstormatronach': 'atronach_storm_summon', 'summontwilight': 'winged twilight_summon', 'summonleastbonewalker': 'bonewalker_summon', 'summonskeleton': 'skeleton_summon', 'summonghost': 'ancestor_ghost_summon', 'summongreaterbonewalker': 'bonewalker_greater_summ', 'summonhunger': 'hunger_summon', 'summonbonelord': 'bonelord_summon', 'summonfabricant': 'fabricant_summon'}
BOUND = {'boundlongsword': 'bound_longsword', 'boundbattleaxe': 'bound_battle_axe', 'bounddagger': 'bound_dagger', 'boundmace': 'bound_mace', 'boundspear': 'bound_spear', 'boundlongbow': 'bound_longbow'}
ALIAS = {'fortifystrength': 'fortifyattribute', 'fortifyagility': 'fortifyattribute', 'fortifylongblade': 'fortifyskill', 'fortifyaxe': 'fortifyskill', 'fortifymarksman': 'fortifyskill', 'fortifyblunt': 'fortifyskill', 'fortifyattack': 'fortifyattackbonus'}


def gap(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def E(eid, mag, dur=1, rng='target', area=0, eff=None, mag2=None, attr=None):
    return {'id': eid, 'eff': eff or ALIAS.get(eid, eid), 'mag': (mag, mag if mag2 is None else mag2), 'dur': dur, 'range': rng, 'area': area, 'attr': attr}


class Spell:
    def __init__(self, name, effects, method='player', fixed=None):
        self.name = name
        self.effects = effects
        self.method = method
        self.fixed = fixed
        self._cost = {}

    registry = None

    def cost(self, mode):
        if Spell.registry is not None:
            Spell.registry[id(self)] = self
        if self.fixed is not None:
            return self.fixed
        if mode not in self._cost:
            costs = data.base_costs(mode)
            effs = [dict(e, id=e['eff']) for e in self.effects]
            self._cost[mode] = int(round(data.spell_cost_effects(effs, costs, self.method)))
        return self._cost[mode]

    def hostile(self):
        return any(e['range'] != 'self' for e in self.effects)


def lerp_attr(base, fav, level):
    return min(100, base + (2.0 if fav else 0.8) * level)


class Actor:
    def __init__(self, name, team, level=1, attrs=None, skills=None, hp=None, mag=0, fat=None, ar=0.0, weapon=None, ammo=None, spells=None,
                 creature=False, carry=0.0, atk_time=None, abil=None, ranged=False, ai=None, pieces_w=0.0, combat=None, magic=None, x=0.0,
                 attacks=None, spd_override=None, hp_regen=0.0, flee=False, unaware=False):
        self.name, self.team, self.level = name, team, level
        a = dict(str=50, int=50, wil=50, agi=50, spd=50, end=50, luck=50)
        a.update(attrs or {})
        self.attrs = a
        self.skills = skills or {}
        self.maxhp = hp
        self.hp = hp
        self.maxmag = mag
        self.mag = mag
        self.maxfat = fat if fat is not None else a['str'] + a['wil'] + a['agi'] + a['end']
        self.fat = self.maxfat
        self.ar = ar
        self.weapon = weapon
        self.ammo = ammo
        self.spells = spells or []
        self.creature = creature
        self.carry = carry
        self.atk_time = atk_time
        self.perm = dict(abil or {})
        self.effects = []
        self.ranged = ranged
        self.ai = ai or []
        self.combat = combat
        self.magic = magic
        self.x = x
        self.attacks = attacks
        self.act = None
        self.dead = False
        self.paralyzed_until = 0.0
        self.silenced_until = 0.0
        self.cast_cd = 0.0
        self.unaware = unaware
        self.bound = None
        self.summoned = False
        self.life_end = None
        self.flee = flee
        self.hp_regen = hp_regen
        self.stat_mod = {}
        self.spd_override = spd_override
        self.start_hp = hp
        self.start_mag = mag
        self.drank = 0
        self.kills = 0
        self.dmg_taken = 0.0
        self.cast_count = 0
        self.fail_count = 0
        self.y = 0.0
        self.attr_dmg = {}
        self.skill_dmg = {}
        self.armor_parts = None
        self.weapon_cond = None
        self.calm_until = 0.0
        self.flee_until = 0.0
        self.flee_base = 0
        self.spent = 0.0
        self.caster = False
        self.npc = not creature

    def mag_of(self, eid):
        s = self.perm.get(eid, 0)
        for e in self.effects:
            if e['id'] == eid and not e.get('once'):
                s += e['mag']
        return s

    def attr(self, n):
        return max(0.0, self.attrs[n] + self.stat_mod.get(n, 0) + self.mag_of('fortifyattribute_' + n) - self.attr_dmg.get(n, 0.0))

    def damage_attr(self, n, amount):
        self.attr_dmg[n] = self.attr_dmg.get(n, 0.0) + amount
        self.refresh_fatigue()

    def refresh_fatigue(self):
        if self.creature:
            return
        ratio = self.fat / self.maxfat if self.maxfat > 0 else 0.0
        self.maxfat = self.attr('str') + self.attr('wil') + self.attr('agi') + self.attr('end')
        self.fat = self.maxfat * ratio

    def weapon_ratio(self):
        if self.weapon_cond is None or not self.weapon or not self.weapon.get('health'):
            return 1.0
        return self.weapon_cond / self.weapon['health']

    def fat_term(self):
        if self.maxfat <= 0:
            return 1.25
        norm = max(0.0, self.fat / self.maxfat)
        return 1.25 - 0.5 * (1 - norm)

    def evasion(self):
        return (self.attr('agi') / 5.0 + self.attr('luck') / 10.0) * self.fat_term() + self.mag_of('sanctuary')

    def skill(self, name):
        if self.creature:
            if name in ('destruction', 'conjuration', 'alteration', 'illusion', 'mysticism', 'restoration'):
                return self.magic
            return self.combat
        v = self.skills.get(name, 5) + self.mag_of('fortifyskill_' + name) - self.skill_dmg.get(name, 0.0)
        return max(0.0, v)

    def armor_rating(self):
        if self.armor_parts is None:
            return self.ar + self.mag_of('shield')
        total = 0.0
        unarmored = self.skill('unarmored')
        for slot in data.ALL_SLOTS:
            weight = data.WEIGHT[slot]
            part = self.armor_parts.get(slot)
            if part is None:
                total += weight * (0.1 * unarmored) * (0.065 * unarmored)
                continue
            total += weight * part['rating'] * self.skill(part['cls']) / 30.0 * part['cond'] / part['health']
        return total + self.mag_of('shield')

    def capacity(self):
        return self.attr('str') * 5.0

    def can_move(self):
        if self.dead or self.paralyzed_until > 0 or self.fat < 0:
            return False
        return self.carry + self.mag_of('burden') <= self.capacity()

    def walk_speed(self, speedmult):
        if self.spd_override:
            return self.spd_override * speedmult
        if self.creature:
            return (5 + 0.01 * self.attr('spd') * (300 - 5)) * speedmult
        w = (100 + 0.01 * self.attr('spd') * 100) * speedmult
        w *= max(0.0, 1.0 - 0.3 * min(1.0, (self.carry + self.mag_of('burden')) / self.capacity()))
        return w

    def run_speed(self, speedmult):
        if self.creature:
            return self.walk_speed(speedmult)
        return self.walk_speed(speedmult) * (0.01 * self.skills.get('athletics', 30) + 1.75)


class Fight:
    def __init__(self, mode, actors, seed, log=False, limit=240.0, enemy_dist=800.0):
        self.mode = mode
        self.rng = random.Random(seed)
        self.t = 0.0
        self.actors = actors
        self.p = [a for a in actors if a.team == 'p' and not a.summoned][0]
        self.logon = log
        self.logl = []
        self.limit = limit
        self.profile = data.profile(mode)
        self.speedmult = self.profile['speed_mult']
        self.costs = data.base_costs(mode)
        self.pending = []
        self.sneak_ready = False

    def log(self, text):
        if self.logon:
            self.logl.append('t=%4.1fs %s' % (self.t, text))

    def foes(self, a):
        return [b for b in self.actors if b.team != a.team and not b.dead]

    def nearest(self, a):
        fs = self.foes(a)
        if not fs:
            return None
        return min(fs, key=lambda b: gap(a, b))

    def dist(self, a, b):
        return gap(a, b)

    def reach(self, a):
        if a.weapon and not a.weapon.get('range'):
            return 128.0 * a.weapon['reach'] + 10
        return 140.0

    def cast_chance(self, a, spell, capped=True, check_mag=True):
        y = 1e9
        low = 0.0
        for e in spell.effects:
            eid = e['eff']
            base = self.costs[eid]
            mn, mx = e['mag']
            dur = e['dur']
            if eid not in data.APPLIED_ONCE:
                dur = max(1.0, dur)
            x = dur * 0.1 * base * 0.5 * (mn + mx) + e['area'] * 0.05 * base
            if e['range'] == 'target':
                x *= 1.5
            x *= 0.5
            school = DB['effects'][eid]['school'].lower()
            s = 2.0 * a.skill(school)
            if s - x < y:
                y = s - x
                low = s
        chance = low - spell.cost(self.mode) + 0.2 * a.attr('wil') + 0.1 * a.attr('luck')
        if a.mag_of('silence') > 0 or a.silenced_until > self.t:
            return 0.0
        chance -= a.mag_of('sound')
        chance *= a.fat_term()
        if capped:
            return max(0.0, min(100.0, chance))
        return max(0.0, chance)

    def hit_chance(self, att, vic, skill):
        defense = 0.0
        if vic.fat >= 0:
            if not (vic.paralyzed_until > self.t or vic.fat < 0 or (vic.unaware and att.team == 'p')):
                defense = vic.evasion()
            defense += min(100.0, 0.2 * vic.mag_of('chameleon'))
        a = skill + att.attr('agi') / 5.0 + att.attr('luck') / 10.0
        a *= att.fat_term()
        a += att.mag_of('fortifyattack') - att.mag_of('blind')
        return round(a - defense)

    def effective_resist(self, eid, target, caster, spell, uncapped_chance):
        res_eff = EL.get(eid)
        res = 0.0
        nomag = eid in data.NO_MAGNITUDE
        if res_eff:
            res += target.mag_of(res_eff)
            weak = 'weaknessto' + {'firedamage': 'fire', 'frostdamage': 'frost', 'shockdamage': 'shock', 'poison': 'poison'}[eid]
            res -= target.mag_of(weak)
            shield = {'firedamage': 'fireshield', 'frostdamage': 'frostshield', 'shockdamage': 'lightningshield'}.get(eid)
            if shield:
                res += target.mag_of(shield)
        elif eid in MAGIC_RES:
            res += target.mag_of('resistmagicka') - target.mag_of('weaknesstomagicka')
            if eid == 'burden' or eid == 'sound':
                pass
        elif eid == 'paralyze':
            res += target.mag_of('resistparalysis')
        elif eid in ('disintegratearmor', 'disintegrateweapon'):
            res += target.mag_of('sanctuary')
        else:
            return 0.0
        x = (target.attr('wil') + 0.1 * target.attr('luck')) * target.fat_term()
        if uncapped_chance > 0:
            x *= 50.0 / uncapped_chance
        roll = self.rng.random() * 100.0
        if nomag:
            roll -= res
        if x <= roll:
            x = 0.0
        else:
            x = 100.0 if nomag else roll / min(x, 100.0)
        return min(x + res, 100.0)

    def wake(self, a):
        if a.unaware and a.team == 'e':
            a.unaware = False

    def start_spell(self, caster, spell, target):
        cost = spell.cost(self.mode)
        before = caster.mag
        caster.mag -= cost
        caster.spent += cost
        caster.cast_count += 1
        if not hasattr(caster, 'spells_used'):
            caster.spells_used = {}
        caster.spells_used[spell.name] = spell
        caster.act = {'kind': 'cast', 'until': self.t + CAST_TIME, 'spell': spell, 'target': target, 'before': before}

    def finish_cast(self, caster, spell, target, before):
        chance = self.cast_chance(caster, spell, True, False)
        if caster.silenced_until > self.t or self.rng.random() * 100.0 >= chance:
            caster.fail_count += 1
            self.log('%s casts %s but fails (%d%% chance), magicka %d->%d' % (caster.name, spell.name, chance, before, caster.mag))
            return
        unc = self.cast_chance(caster, spell, False, False)
        cost = spell.cost(self.mode)
        if not spell.hostile() or all(e['range'] == 'self' for e in spell.effects):
            self.log('%s casts %s (cost %d, magicka %d->%d)' % (caster.name, spell.name, cost, before, caster.mag))
        else:
            self.log('%s casts %s on %s (cost %d, chance %d%%, magicka %d->%d)' % (caster.name, spell.name, target.name if target else '-', cost, chance, before, caster.mag))
        for e in spell.effects:
            if e['range'] == 'self':
                self.apply_effect(caster, caster, spell, e, unc, direct=True)
                continue
            if target is None:
                continue
            delay = self.dist(caster, target) / 1000.0 if e['range'] == 'target' else 0.0
            self.pending.append({'at': self.t + delay, 'caster': caster, 'spell': spell, 'effect': e, 'target': target, 'unc': unc})
            if e['range'] != 'self' and caster.team == 'p':
                self.wake(target)

    def resolve_pending(self):
        keep = []
        for p in self.pending:
            if p['at'] > self.t + 1e-9:
                keep.append(p)
                continue
            c, t, e, sp = p['caster'], p['target'], p['effect'], p['spell']
            if c.dead or t.dead and not e.get('self'):
                continue
            targets = [t]
            if e['area'] > 0:
                r = e['area'] * data.UNITS_PER_FOOT
                targets = [b for b in self.actors if b is not c and not b.dead and gap(b, t) <= r]
            for tg in targets:
                self.apply_effect(c, tg, sp, e, p['unc'], direct=False)
        self.pending = keep

    def apply_effect(self, caster, target, spell, e, unc, direct, reflected=False):
        eid = e['id']
        mag = self.rng.uniform(e['mag'][0], e['mag'][1]) if e['mag'][0] != e['mag'][1] else e['mag'][0]
        dur = e['dur']
        hostile = (eid in HARMFUL) and not direct
        control = (eid in CONTROL) and not direct
        if (hostile or control) and target is not caster:
            refl = target.mag_of('reflect')
            if hostile and refl > 0 and not reflected and self.rng.random() * 100 < refl:
                self.log('%s reflects %s back at %s' % (target.name, spell.name, caster.name))
                return self.apply_effect(target, caster, spell, e, unc, False, reflected=True)
            ab = target.mag_of('spellabsorption')
            if ab > 0 and self.rng.random() * 100 < ab:
                target.mag = min(target.maxmag, target.mag + spell.cost(self.mode))
                self.log('%s absorbs %s (+%d magicka)' % (target.name, spell.name, spell.cost(self.mode)))
                return
            m = self.effective_resist(eid, target, caster, spell, unc)
            if eid in data.NO_MAGNITUDE and m >= 100:
                self.log('%s resists %s' % (target.name, eid))
                return
            if eid not in data.NO_MAGNITUDE:
                mag *= 1 - m / 100.0
                if m >= 100:
                    self.log('%s fully resists %s' % (target.name, spell.name))
                    return
            if hostile:
                self.wake(target)
        if control:
            return self.apply_control(target, eid, mag, dur)
        if eid in SUMMON:
            self.summon(caster, SUMMON[eid], dur)
            return
        if eid in BOUND:
            wp = data.weapon(BOUND[eid])
            if not caster.bound:
                caster.bound_restore = caster.weapon
            caster.bound = (wp, self.t + dur)
            caster.weapon = wp
            self.log('%s: %s appears' % (caster.name, BOUND[eid]))
            return
        rec = {'id': eid, 'mag': mag, 'left': dur, 'src': caster, 'hp0': target.hp, 'spell': spell.name if spell else '-', 'attr': e.get('attr')}
        if eid in ONCE:
            if eid in ('drainskill', 'absorbskill') and not target.npc:
                return
            rec['once'] = True
            rec['applied'] = mag
            self.apply_once(caster, target, rec)
        elif eid in ('damageskill',) and not target.npc:
            return
        elif eid in ('disintegratearmor', 'disintegrateweapon') and not target.npc:
            return
        elif eid == 'paralyze':
            target.paralyzed_until = max(target.paralyzed_until, self.t + dur)
            target.act = None
            rec['mag'] = 1
        elif eid == 'silence':
            target.silenced_until = max(target.silenced_until, self.t + dur)
        if eid == 'fortifyagility':
            rec['id'] = 'fortifyattribute_agi'
        if eid == 'fortifystrength':
            rec['id'] = 'fortifyattribute_str'
        if eid in ('fortifylongblade', 'fortifyaxe', 'fortifymarksman', 'fortifyblunt'):
            rec['id'] = 'fortifyskill_' + {'fortifylongblade': 'longblade', 'fortifyaxe': 'axe', 'fortifymarksman': 'marksman', 'fortifyblunt': 'bluntweapon'}[eid]
        target.effects.append(rec)

    def apply_once(self, caster, target, rec):
        eid, mag = rec['id'], rec['applied']
        if eid == 'drainhealth':
            target.hp -= mag
            self.check_death(target, caster)
        elif eid == 'drainfatigue':
            target.fat -= mag
        elif eid == 'drainmagicka':
            target.mag -= mag
        elif eid == 'drainattribute':
            target.damage_attr(rec['attr'], mag)
        elif eid == 'absorbattribute':
            target.damage_attr(rec['attr'], mag)
            caster.stat_mod[rec['attr']] = caster.stat_mod.get(rec['attr'], 0) + mag
            caster.refresh_fatigue()
        elif eid == 'drainskill':
            target.skill_dmg[rec['attr']] = target.skill_dmg.get(rec['attr'], 0.0) + mag
        elif eid == 'absorbskill':
            target.skill_dmg[rec['attr']] = target.skill_dmg.get(rec['attr'], 0.0) + mag
            caster.skill_dmg[rec['attr']] = caster.skill_dmg.get(rec['attr'], 0.0) - mag

    def revert_once(self, owner, rec):
        eid, mag = rec['id'], rec['applied']
        if eid == 'drainhealth':
            owner.hp = min(owner.maxhp, owner.hp + mag)
        elif eid == 'drainfatigue':
            owner.fat = min(owner.maxfat, owner.fat + mag)
        elif eid == 'drainmagicka':
            owner.mag = min(owner.maxmag, owner.mag + mag)
        elif eid in ('drainattribute', 'absorbattribute'):
            owner.attr_dmg[rec['attr']] = owner.attr_dmg.get(rec['attr'], 0.0) - mag
            if eid == 'absorbattribute' and rec['src'] is not None:
                rec['src'].stat_mod[rec['attr']] = rec['src'].stat_mod.get(rec['attr'], 0) - mag
                rec['src'].refresh_fatigue()
            owner.refresh_fatigue()
        elif eid in ('drainskill', 'absorbskill'):
            owner.skill_dmg[rec['attr']] = owner.skill_dmg.get(rec['attr'], 0.0) - mag
            if eid == 'absorbskill' and rec['src'] is not None:
                rec['src'].skill_dmg[rec['attr']] = rec['src'].skill_dmg.get(rec['attr'], 0.0) + mag

    def apply_control(self, target, eid, mag, dur):
        wants_npc = eid.endswith('humanoid')
        if target is self.p or target.npc != wants_npc or mag <= 0:
            self.log('%s has no effect on %s' % (eid, target.name))
            return
        if eid.startswith('calm'):
            target.calm_until = self.t + dur
            target.calmed_once = True
            target.act = None
            self.log('%s is calmed for %ds' % (target.name, dur))
        elif eid.startswith('demoralize'):
            if target.flee_base + mag < 100:
                self.log('%s is demoralized by %d but flee stays below 100' % (target.name, mag))
                return
            target.flee_until = self.t + dur
            target.act = None
            self.log('%s flees for %ds' % (target.name, dur))
        else:
            target.frenzied = True
            self.log('%s is frenzied but was already hostile' % target.name)

    def summon(self, caster, rid, dur):
        r = DB['creatures'][rid]
        d = r['data']
        ab = ability_map(r['spells'])
        s = Actor(r['name'] + ' (summoned)', caster.team, d['level'], dict(str=d['strength'], int=d['intelligence'], wil=d['willpower'], agi=d['agility'], spd=d['speed'], end=d['endurance'], luck=d['luck']),
                  hp=d['health'], mag=d['magicka'], fat=d['fatigue'], creature=True, abil=ab, combat=d['combat'], magic=d['magic'],
                  attacks=[tuple(d['attack1']), tuple(d['attack2']), tuple(d['attack3'])], x=caster.x + (60 if caster.team == 'p' else -60))
        s.summoned = True
        s.life_end = self.t + dur
        s.ar = 0.0
        s.spells_ai = [sp for sp in r['spells']]
        self.add_creature_spells(s, r)
        self.actors.append(s)
        self.log('%s summons %s (hp %d)' % (caster.name, r['name'], d['health']))

    def add_creature_spells(self, a, r):
        pass

    def check_death(self, a, killer=None):
        if a.hp <= 0 and not a.dead:
            a.dead = True
            for rec in a.effects:
                if rec['id'] in ('absorbattribute', 'absorbskill'):
                    self.revert_once(a, rec)
            a.effects = []
            self.log('%s dies' % a.name)
            if killer is not None:
                killer.kills += 1

    def damage(self, target, amt, src, kind):
        if target.dead or amt <= 0:
            return
        target.hp -= amt
        target.dmg_taken += amt
        if src is not None:
            self.wake(target)
            if src.team != target.team:
                target.calm_until = 0.0
        self.check_death(target, src)

    def melee_damage(self, att, vic, weapon_dmg_range, strength, skill_name, weapon, sneak):
        lo, hi = weapon_dmg_range
        d = lo + (hi - lo) * strength
        if not att.creature:
            d *= 0.5 + att.attr('str') * 0.01
            d *= att.weapon_ratio()
        res = vic.mag_of('resistnormalweapons')
        if res and not (weapon and ('IGNORES_NORMAL' in weapon.get('flags', ''))):
            d *= max(0.0, 1 - res / 100.0)
        if sneak:
            d *= 4.0 if not (weapon and weapon.get('range')) else 1.5
        if vic.fat < 0:
            d *= 1.5
        return d

    def armor_reduce(self, d, vic):
        ar = vic.armor_rating()
        if d <= 0:
            return 0.0
        return d * max(d / (d + ar), 0.25)

    def elemental_shields(self, att, vic):
        for sh, el, resname in (('fireshield', 'firedamage', 'resistfire'), ('lightningshield', 'shockdamage', 'resistshock'), ('frostshield', 'frostdamage', 'resistfrost')):
            m = vic.mag_of(sh)
            if not m:
                continue
            save = att.skill('destruction') + 0.2 * att.attr('wil') + 0.1 * att.attr('luck')
            norm = 1 if att.maxfat == 0 else max(0.0, att.fat / att.maxfat)
            save *= 1.25 * norm
            x = max(0.0, save - self.rng.randrange(100))
            x = min(100.0, x + att.mag_of(resname))
            mult = self.profile['shield_mult']
            dm = mult * m * (1 - 0.01 * x)
            att.hp -= dm
            att.dmg_taken += dm
            if self.logon:
                self.log('  %s shield burns %s for %.1f' % (vic.name, att.name, dm))
            self.check_death(att, vic)

    def do_attack(self, a, tgt):
        if a.weapon and a.weapon.get('range'):
            skill = a.skill('marksman')
        elif a.weapon:
            skill = a.skill(SKILL_OF_WEAPON.get(a.weapon['type'], 'longblade'))
        else:
            skill = a.skill('handtohand') if not a.creature else a.combat
        hc = self.hit_chance(a, tgt, skill)
        strength = 1.0 if a.team == 'p' and not a.summoned else min(1.0, 0.1 + self.rng.random())
        if a.creature:
            atk = [x for x in a.attacks if x[1] > 0]
            lo, hi = self.rng.choice(atk) if atk else (1, 3)
            rng_ = (lo, hi)
            wpn = None
            sneak = False
        else:
            w = a.weapon
            if w is None:
                rng_ = (1, 3)
            else:
                rng_ = (w['min'], w['max'])
                if w.get('range') and a.ammo:
                    rng_ = (w['min'] + a.ammo['min'], w['max'] + a.ammo['max'])
            wpn = w
            if w and w.get('range') and a.ammo:
                wpn = dict(w, flags=w['flags'] + ' ' + a.ammo.get('flags', ''))
            sneak = a is self.p and self.sneak_ready and tgt.unaware
        cost = 2.0 + (a.weapon['weight'] * strength * 0.25 if a.weapon else 0)
        a.fat -= cost
        hit = self.rng.randrange(100) < hc
        if sneak:
            self.sneak_ready = False
        if not hit:
            self.log('%s attacks %s: miss (hit chance %d%%)' % (a.name, tgt.name, hc))
            return
        d = self.melee_damage(a, tgt, rng_, strength, None, wpn, sneak)
        if a.weapon and a.weapon.get('range') is False and a.weapon.get('type') == 'x':
            pass
        d = self.armor_reduce(d, tgt)
        hp0 = tgt.hp
        self.damage(tgt, d, a, 'melee')
        if a.team == 'p' or a.summoned or True:
            self.log('%s hits %s for %.0f%s (hit %d%%), %s hp %.0f->%.0f' % (a.name, tgt.name, d, ' SNEAK' if sneak else '', hc, tgt.name, hp0, max(0, tgt.hp)))
        if not a.weapon or not a.weapon.get('range'):
            self.elemental_shields(a, tgt)

    def tick_effect(self, a, e):
        eid = e['id']
        amount = e['mag'] * DT
        if eid in HEALTH_DOT:
            if eid == 'absorbhealth' and e['src'] and not e['src'].dead:
                e['src'].hp = min(e['src'].maxhp, e['src'].hp + amount)
            self.damage(a, amount, e['src'], 'spell')
        elif eid == 'damagefatigue':
            a.fat = max(0.0, a.fat - amount)
        elif eid == 'absorbfatigue':
            a.fat = max(0.0, a.fat - amount)
            if e['src'] and not e['src'].dead:
                e['src'].fat = min(e['src'].maxfat, e['src'].fat + amount)
        elif eid == 'damagemagicka':
            a.mag = max(0.0, a.mag - amount)
        elif eid == 'restorehealth':
            a.hp = min(a.maxhp, a.hp + amount)
        elif eid == 'restoremagicka':
            a.mag = min(a.maxmag, a.mag + amount)
        elif eid == 'restorefatigue':
            a.fat = min(a.maxfat, a.fat + amount)
        elif eid == 'damageattribute':
            a.damage_attr(e['attr'], min(a.attr(e['attr']), amount))
        elif eid == 'damageskill':
            a.skill_dmg[e['attr']] = a.skill_dmg.get(e['attr'], 0.0) + min(a.skill(e['attr']), amount)
        elif eid == 'disintegratearmor':
            self.disintegrate_armor(a, amount)
        elif eid == 'disintegrateweapon':
            self.disintegrate_weapon(a, amount)

    def disintegrate_armor(self, a, amount):
        if not a.armor_parts:
            return
        for slot in DISINTEGRATE_SLOTS:
            part = a.armor_parts.get(slot)
            if part is not None and part['cond'] > 0:
                part['cond'] = max(0.0, part['cond'] - amount)
                return

    def disintegrate_weapon(self, a, amount):
        if not a.weapon or not a.weapon.get('health') or a.bound:
            return
        if a.weapon_cond is None:
            a.weapon_cond = float(a.weapon['health'])
        a.weapon_cond = max(0.0, a.weapon_cond - amount)

    def step_effects(self):
        for a in self.actors:
            if a.dead:
                continue
            if a.paralyzed_until > 0 and a.paralyzed_until <= self.t:
                a.paralyzed_until = 0.0
            if a.bound and a.bound[1] <= self.t:
                a.weapon = a.bound_restore if hasattr(a, 'bound_restore') else a.weapon
                a.bound = None
            keep = []
            for e in a.effects:
                if e['left'] > 0:
                    self.tick_effect(a, e)
                e['left'] -= DT
                if e['left'] > 1e-9:
                    keep.append(e)
                    continue
                if e['id'] in HEALTH_DOT and e['src'] is not a and self.logon:
                    self.log('  (%s on %s ended: hp %.0f->%.0f)' % (e['spell'], a.name, e['hp0'], max(0, a.hp)))
                if e.get('once'):
                    self.revert_once(a, e)
                if a.dead:
                    break
            a.effects = keep if not a.dead else []
            if a.dead:
                continue
            if a.fat < a.maxfat:
                a.fat = min(a.maxfat, a.fat + (2.5 + 0.02 * a.attr('end')) * DT)
            if a.hp_regen and a.hp < a.maxhp:
                a.hp = min(a.maxhp, a.hp + a.hp_regen * DT)
            if a.summoned and a.life_end <= self.t:
                a.dead = True
                self.log('%s vanishes' % a.name)
            if a.fat < 0 and not getattr(a, 'ko_logged', False):
                a.ko_logged = True
                a.act = None
                self.log('%s is knocked out (fatigue %.0f)' % (a.name, a.fat))
            if a.fat >= 0:
                a.ko_logged = False

    def move_toward(self, a, tgt, run=True):
        if not a.can_move():
            return False
        sp = (a.run_speed(self.speedmult) if run else a.walk_speed(self.speedmult)) * DT
        distance = gap(a, tgt)
        if distance <= sp:
            a.x, a.y = tgt.x, tgt.y
        else:
            a.x += (tgt.x - a.x) / distance * sp
            a.y += (tgt.y - a.y) / distance * sp
        return True

    def move_away(self, a, tgt):
        if not a.can_move():
            return False
        sp = a.run_speed(self.speedmult) * DT
        distance = gap(a, tgt)
        if distance == 0:
            a.x -= sp
            return True
        a.x += (a.x - tgt.x) / distance * sp
        a.y += (a.y - tgt.y) / distance * sp
        return True

    def enemy_ai(self, a):
        tgt = self.nearest(a)
        if tgt is None:
            return
        d = self.dist(a, tgt)
        if a.calm_until > self.t:
            return
        if a.flee_until > self.t:
            self.move_away(a, tgt)
            return
        if a.ai and a.cast_cd <= self.t and a.silenced_until <= self.t:
            for rule in a.ai:
                sp, cond = rule
                cost = sp.cost(self.mode)
                if a.mag < cost:
                    continue
                if cond and not cond(self, a, tgt):
                    continue
                if sp.hostile() and d > 3500:
                    continue
                self.start_spell(a, sp, tgt if sp.hostile() else a)
                a.cast_cd = self.t + CAST_TIME + 0.5
                return
        if a.ranged and a.weapon and a.weapon.get('range'):
            if d > 3000:
                self.move_toward(a, tgt)
                return
            a.act = {'kind': 'shoot', 'until': self.t + 1.6, 'target': tgt}
            return
        if a.ranged and not a.weapon and a.ai:
            return
        if d > self.reach(a):
            self.move_toward(a, tgt)
            return
        t_atk = a.atk_time or (1.1 / a.weapon['speed'] + 0.1 if a.weapon else 1.2)
        a.act = {'kind': 'melee', 'until': self.t + t_atk, 'target': tgt}

    def run(self, policy):
        p = self.p
        for a in self.actors:
            if a.team == 'e':
                a.x = a.x if a.x else 800.0
        while self.t < self.limit:
            self.t = round(self.t + DT, 6)
            self.resolve_pending()
            self.step_effects()
            alive_e = [a for a in self.actors if a.team == 'e' and not a.dead]
            if p.dead or not alive_e:
                break
            for a in list(self.actors):
                if a.dead or a.paralyzed_until > self.t or a.fat < 0:
                    continue
                if a.act:
                    if a.act['until'] <= self.t + 1e-9:
                        self.finish_act(a)
                    else:
                        continue
                if a.dead:
                    continue
                if a is p:
                    policy(self, p)
                elif a.team == 'e' or a.summoned:
                    if a.team == 'p':
                        self.ally_ai(a)
                    else:
                        self.enemy_ai(a)
        return not p.dead and not [a for a in self.actors if a.team == 'e' and not a.dead]

    def ally_ai(self, a):
        tgt = self.nearest(a)
        if tgt is None:
            return
        if self.dist(a, tgt) > self.reach(a):
            self.move_toward(a, tgt)
            return
        a.act = {'kind': 'melee', 'until': self.t + 1.2, 'target': tgt}

    def act_melee(self, a, tgt):
        w = a.weapon
        a.act = {'kind': 'melee', 'until': self.t + (1.1 / w['speed'] if w else 1.1), 'target': tgt}

    def act_shoot(self, a, tgt):
        a.act = {'kind': 'shoot', 'until': self.t + 1.6, 'target': tgt}

    def act_drink(self, a, effect):
        a.act = {'kind': 'drink', 'until': self.t + 0.5, 'effect': effect}
        self.log('%s drinks a potion' % a.name)

    def finish_act(self, a):
        act = a.act
        a.act = None
        k = act['kind']
        if k == 'cast':
            self.finish_cast(a, act['spell'], act['target'], act['before'])
        elif k in ('melee', 'shoot'):
            tgt = act['target']
            if tgt.dead:
                return
            if k == 'melee' and self.dist(a, tgt) > self.reach(a) + 20:
                return
            if k == 'shoot' and a.ammo is not None:
                pass
            self.do_attack(a, tgt)
        elif k == 'drink':
            self.apply_effect(a, a, None, act['effect'], 100, True)


def ability_map(spell_ids):
    ab = {}
    for sid in spell_ids:
        sp = DB['spells'].get(sid)
        if not sp or sp['type'] != 'Ability':
            continue
        for e in sp['effects']:
            eid = e['magic_effect'].lower()
            ab[eid] = ab.get(eid, 0) + e['max_magnitude']
    return ab


def from_creature(rid, team='e', x=800.0, name=None, ai=None, carry=0.0):
    r = DB['creatures'][rid]
    d = r['data']
    ab = ability_map(r['spells'])
    a = Actor(name or r['name'], team, d['level'], dict(str=d['strength'], int=d['intelligence'], wil=d['willpower'], agi=d['agility'], spd=d['speed'], end=d['endurance'], luck=d['luck']),
              hp=d['health'], mag=d['magicka'], fat=d['fatigue'], creature=True, abil=ab, combat=d['combat'], magic=d['magic'],
              attacks=[tuple(d['attack1']), tuple(d['attack2']), tuple(d['attack3'])], x=x, ai=ai, carry=carry)
    a.ar = 0.0
    a.rec = r
    a.flee_base = r['ai']['flee']
    return a
