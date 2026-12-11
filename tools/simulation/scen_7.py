from scen_6 import *

SPELL_LEVELS = (5, 10, 20, 30, 40)
DUEL_DISTANCE = 1000.0
ATTR_TICK = {5: 5, 10: 8, 20: 12, 30: 15, 40: 20}
ATTR_DRAIN = {5: 20, 10: 30, 20: 50, 30: 60, 40: 70}
ATTR_SECONDS = 10
ABSORB_HEALTH = {5: 10, 10: 15, 20: 25, 30: 35, 40: 45}
ABSORB_FATIGUE = {5: 40, 10: 50, 20: 60, 30: 70, 40: 80}
SOUND_MAG = {5: 30, 10: 40, 20: 50, 30: 60, 40: 70}
SOUND_SECONDS = 8
BLIND_MAG = {5: 40, 10: 50, 20: 60, 30: 70, 40: 80}
DISINTEGRATE_MAG = {5: 20, 10: 30, 20: 50, 30: 70, 40: 90}
DISINTEGRATE_SECONDS = 5
SKILL_TICK = {5: 5, 10: 8, 20: 12, 30: 15, 40: 20}
SKILL_DRAIN = {5: 30, 10: 50, 20: 80, 30: 100, 40: 100}
SKILL_SECONDS = 10
WEAKNESS_MAG = 40
WEAKNESS_SECONDS = 10
CONTROL_SECONDS = 10
PARALYZE_SECONDS = 5
SILENCE_SECONDS = 10


def mage_dagger(level):
    if level <= 5:
        return 'iron dagger'
    if level <= 10:
        return 'steel dagger'
    if level <= 20:
        return 'glass dagger'
    return 'daedric dagger'


def spell_mage(mode, level):
    return pc('Mage', level, mode, 'breton', ('int', 'wil'), prims=('destruction', 'illusion', 'mysticism', 'alteration'), secs=('restoration', 'conjuration'), sign='mage',
              weapon=mage_dagger(level), extra_skills={'shortblade': 20 + level, 'unarmored': 25 + level})


def duel_target(mode, level, hybrid=False):
    if not hybrid:
        target = duel_fighter(mode, level, name='Fighter')
        target.x = DUEL_DISTANCE
        return target
    pieces, shield, weapon, skill, race = gear_for(level)
    target = spellsword(mode, level, weapon, pieces, shield, race='imperial', name='Spellsword', wskill=skill)
    target.team = 'e'
    target.x = DUEL_DISTANCE
    bolt = fire(fmag(level))
    target.ai = [(bolt, lambda f, a, t: gap(a, t) > 200 and f.rng.random() < 0.7)]
    return target


def target_skill(level):
    return 'axe' if 'axe' in gear_for(level)[2] else 'longblade'


def immobilizing_burden(level):
    target = duel_fighter('vanilla', level)
    return int(target.capacity() - target.carry) + 30


def knockout_magnitude(level):
    return int(duel_fighter('vanilla', level).maxfat * 1.5)


def one_cast(flag, cond=None):
    def cast_condition(f, p, t):
        if getattr(t, flag, False):
            return False
        return cond(f, p, t) if cond else True
    return cast_condition


def in_flight(f, sp):
    return any(entry['spell'] is sp for entry in f.pending)


def gated(sp, cond=None):
    def condition(f, p, t):
        if in_flight(f, sp):
            return False
        return cond(f, p, t) if cond else True
    return r_cast(sp, cond=condition, minchance=30)


def up_and_missing(sp):
    return lambda f, p, t: not active_on(t, sp) and tgt_not_down(f, p, t)


def debuff_rule(sp, extra=None):
    def condition(f, p, t):
        if active_on(t, sp) or not tgt_not_down(f, p, t):
            return False
        return extra(f, p, t) if extra else True
    return gated(sp, condition)


def kite_when_slow(nuke, distance=420):
    return r_kite(distance, cond=lambda f, p, t: p.mag >= nuke.cost(f.mode) and (not t.can_move() or slow_foe(f, p, t)))


def spec_fire(level):
    sp = fire(fmag(level))
    return 'Fire %d nuke alone' % fmag(level), False, lambda mode: rules(r_cast(sp), r_melee()), 'Reference: the single-target Fire nuke with the dagger as fallback.'


def spec_damage_health(level):
    sp = dmgh(fmag(level))
    return 'Damage Health %d alone' % fmag(level), False, lambda mode: rules(r_cast(sp), r_melee()), 'Reference: Damage Health 1 s with the dagger as fallback. Resist Magicka of the target applies.'


def spec_poison(level):
    sp = S('Poison %d' % fmag(level), E('poison', fmag(level), 1, 'target'))
    return 'Poison %d alone' % fmag(level), False, lambda mode: rules(r_cast(sp), r_melee()), 'Poison 1 s with the dagger as fallback. Poison resistance of the target applies.'


def spec_absorb_health(level):
    sp = S('Absorb Health %d/4s' % ABSORB_HEALTH[level], E('absorbhealth', ABSORB_HEALTH[level], 4, 'target'))
    return sp.name + ' alone', False, lambda mode: rules(gated(sp, up_and_missing(sp)), r_melee()), 'Absorb Health ticks every second, hurts the target and heals the caster by the same amount. It is refreshed when it ends.'


def spec_absorb_fatigue(level):
    sp = S('Absorb Fatigue %d/5s' % ABSORB_FATIGUE[level], E('absorbfatigue', ABSORB_FATIGUE[level], 5, 'target'))
    return sp.name + ' + dagger', False, lambda mode: rules(gated(sp, up_and_missing(sp)), r_melee()), 'Absorb Fatigue drains the target fatigue down to 0 (not into knockout) and adds it to the caster. Low fatigue lowers hit chance and evasion.'


def spec_absorb_attribute(level):
    sp = S('Absorb Strength %d/%ds' % (ATTR_DRAIN[level], ATTR_SECONDS), E('absorbattribute', ATTR_DRAIN[level], ATTR_SECONDS, 'target', attr='str'))
    return sp.name + ' + dagger', False, lambda mode: rules(gated(sp, up_and_missing(sp)), r_melee()), 'Absorb Attribute lowers target Strength and raises the caster Strength by the same amount for 10 s, then both return.'


def attribute_tick_spec(attr, label, with_kite):
    def spec(level):
        sp = S('Damage %s %d/10s' % (label, ATTR_TICK[level]), E('damageattribute', ATTR_TICK[level], 10, 'target', attr=attr))
        nuke = fire(fmag(level))

        def make(mode):
            opening = [debuff_rule(sp)]
            if with_kite:
                opening.append(kite_when_slow(nuke))
            return rules(*opening, r_cast(nuke), r_melee())
        return sp.name + ' + Fire', False, make, 'Damage Attribute ticks every second for 10 s and stays until restored. %s' % ATTRIBUTE_NOTES[attr]
    return spec


def attribute_drain_spec(attr, label):
    def spec(level):
        sp = S('Drain %s %d/%ds' % (label, ATTR_DRAIN[level], ATTR_SECONDS), E('drainattribute', ATTR_DRAIN[level], ATTR_SECONDS, 'target', attr=attr))
        nuke = fire(fmag(level))
        return sp.name + ' + Fire', False, lambda mode: rules(debuff_rule(sp), r_cast(nuke), r_melee()), 'Drain Attribute applies once for 10 s and then returns. %s' % ATTRIBUTE_NOTES[attr]
    return spec


ATTRIBUTE_NOTES = {
    'str': 'Strength scales weapon damage (0.5 + Strength x 0.01), carrying capacity (Strength x 5) and maximum fatigue.',
    'agi': 'Agility feeds hit chance, evasion and maximum fatigue.',
    'spd': 'Speed sets walking and running speed.',
}


def spec_silence(level):
    sp = S('Silence %ds' % SILENCE_SECONDS, E('silence', 1, SILENCE_SECONDS, 'target'))
    return sp.name + ' + dagger', True, lambda mode: rules(gated(sp, lambda f, p, t: t.silenced_until <= f.t and tgt_not_down(f, p, t)), r_melee()), 'The opponent is a spellsword who throws Fire. Silence stops his casting for 10 s and a resisted cast is lost.'


def spec_silence_nuke(level):
    sp = S('Silence %ds' % SILENCE_SECONDS, E('silence', 1, SILENCE_SECONDS, 'target'))
    nuke = fire(fmag(level))
    return sp.name + ' + Fire', True, lambda mode: rules(gated(sp, lambda f, p, t: t.silenced_until <= f.t and tgt_not_down(f, p, t)), r_cast(nuke), r_melee()), 'The opponent is a spellsword who throws Fire. Silence first, then the mage nukes while the spellsword cannot answer.'


def spec_sound(level):
    sp = S('Sound %d/%ds' % (SOUND_MAG[level], SOUND_SECONDS), E('sound', SOUND_MAG[level], SOUND_SECONDS, 'target'))
    nuke = fire(fmag(level))
    return sp.name + ' + Fire', True, lambda mode: rules(debuff_rule(sp), r_cast(nuke), r_melee()), 'The opponent is a spellsword who throws Fire. Sound subtracts its magnitude from his spell success chance.'


def spec_blind_nuke(level):
    sp = S('Blind %d/15s' % BLIND_MAG[level], E('blind', BLIND_MAG[level], 15, 'target'))
    nuke = fire(fmag(level))
    return sp.name + ' + Fire', False, lambda mode: rules(debuff_rule(sp), r_cast(nuke), r_melee()), 'Blind subtracts its magnitude from the hit chance of the target for 15 s.'


def spec_blind_dagger(level):
    sp = S('Blind %d/15s' % BLIND_MAG[level], E('blind', BLIND_MAG[level], 15, 'target'))
    return sp.name + ' + dagger', False, lambda mode: rules(debuff_rule(sp), r_melee()), 'Blind subtracts its magnitude from the hit chance of the target for 15 s. The mage fights with the dagger.'


def paralyze_spell():
    return S('Paralyze %ds' % PARALYZE_SECONDS, E('paralyze', 1, PARALYZE_SECONDS, 'target'))


def spec_paralyze_dagger(level):
    sp = paralyze_spell()
    return sp.name + ' + dagger', False, lambda mode: rules(gated(sp, lambda f, p, t: t.paralyzed_until <= f.t), r_melee()), 'Paralysis stops the target and removes its evasion. The Willpower resist roll can negate it.'


def spec_paralyze_nuke(level):
    sp = paralyze_spell()
    nuke = fire(fmag(level))
    return sp.name + ' + Fire', False, lambda mode: rules(gated(sp, lambda f, p, t: t.paralyzed_until <= f.t), r_cast(nuke), r_melee()), 'Paralysis stops the target and removes its evasion. The Willpower resist roll can negate it.'


def spec_burden(level):
    sp = S('Burden %d/10s' % immobilizing_burden(level), E('burden', immobilizing_burden(level), 10, 'target'))
    nuke = fire(fmag(level))
    return sp.name + ' + Fire', False, lambda mode: rules(debuff_rule(sp), r_cast(nuke), r_melee()), 'Burden raises the carried weight past capacity (Strength x 5), so the target cannot walk.'


def spec_drain_fatigue(level):
    sp = S('Drain Fatigue %d/6s' % knockout_magnitude(level), E('drainfatigue', knockout_magnitude(level), 6, 'target'))
    return sp.name + ' + dagger', False, lambda mode: rules(debuff_rule(sp), r_melee()), 'Drain Fatigue pushes fatigue below 0. A knocked-out target cannot act, cannot evade and takes x1.5 damage.'


def spec_drain_fatigue_nuke(level):
    sp = S('Drain Fatigue %d/6s' % knockout_magnitude(level), E('drainfatigue', knockout_magnitude(level), 6, 'target'))
    nuke = fire(fmag(level))
    return sp.name + ' + Fire', False, lambda mode: rules(debuff_rule(sp), r_cast(nuke), r_melee()), 'Drain Fatigue pushes fatigue below 0, then the mage nukes the helpless target.'


def spec_damage_fatigue(level):
    magnitude = int(duel_fighter('vanilla', level).maxfat / 8)
    sp = S('Damage Fatigue %d/10s' % magnitude, E('damagefatigue', magnitude, 10, 'target'))
    return sp.name + ' + dagger', False, lambda mode: rules(debuff_rule(sp), r_melee()), 'Damage Fatigue cannot take fatigue below 0, so it never knocks out. A target at 0 fatigue only loses the fatigue term of hit chance and evasion.'


def weakness_spec(weak_id, label, nuke_maker, nuke_label):
    def spec(level):
        weak = S('Weakness to %s %d/%ds' % (label, WEAKNESS_MAG, WEAKNESS_SECONDS), E(weak_id, WEAKNESS_MAG, WEAKNESS_SECONDS, 'target'))
        nuke = nuke_maker(level)
        return weak.name + ' + ' + nuke_label, False, lambda mode: rules(debuff_rule(weak), r_cast(nuke), r_melee()), 'Weakness lowers the matching resistance of the target. Resist Magicka of the target can resist the weakness spell.'
    return spec


def spec_weakness_magicka(level):
    weak = S('Weakness to Magicka %d/%ds' % (WEAKNESS_MAG, WEAKNESS_SECONDS), E('weaknesstomagicka', WEAKNESS_MAG, WEAKNESS_SECONDS, 'target'))
    nuke = dmgh(fmag(level))
    return weak.name + ' + Damage Health', False, lambda mode: rules(debuff_rule(weak), r_cast(nuke), r_melee()), 'Weakness to Magicka lowers the Resist Magicka that blocks Damage Health.'


def spec_disintegrate_armor(level):
    sp = S('Disintegrate Armor %d/%ds' % (DISINTEGRATE_MAG[level], DISINTEGRATE_SECONDS), E('disintegratearmor', DISINTEGRATE_MAG[level], DISINTEGRATE_SECONDS, 'target'))
    return sp.name + ' + dagger', False, lambda mode: rules(debuff_rule(sp), r_melee()), 'Disintegrate Armor wears down one worn piece at a time (shield first, then cuirass, pauldrons, gauntlets, helmet, greaves, boots). Armor rating follows the condition of each piece. It cannot be resisted.'


def spec_disintegrate_weapon(level):
    sp = S('Disintegrate Weapon %d/%ds' % (DISINTEGRATE_MAG[level], DISINTEGRATE_SECONDS), E('disintegrateweapon', DISINTEGRATE_MAG[level], DISINTEGRATE_SECONDS, 'target'))
    return sp.name + ' + dagger', False, lambda mode: rules(debuff_rule(sp), r_melee()), 'Disintegrate Weapon wears down the weapon condition and weapon damage scales with condition. It cannot be resisted.'


def spec_damage_skill(level):
    skill = target_skill(level)
    sp = S('Damage %s %d/%ds' % (skill, SKILL_TICK[level], SKILL_SECONDS), E('damageskill', SKILL_TICK[level], SKILL_SECONDS, 'target', attr=skill))
    return sp.name + ' + dagger', False, lambda mode: rules(debuff_rule(sp), r_melee()), 'Damage Skill ticks every second for 10 s on the weapon skill of the opponent and lowers its hit chance until restored.'


def spec_drain_skill(level):
    skill = target_skill(level)
    sp = S('Drain %s %d/%ds' % (skill, SKILL_DRAIN[level], SKILL_SECONDS), E('drainskill', SKILL_DRAIN[level], SKILL_SECONDS, 'target', attr=skill))
    return sp.name + ' + dagger', False, lambda mode: rules(debuff_rule(sp), r_melee()), 'Drain Skill applies once for 10 s on the weapon skill of the opponent and lowers its hit chance.'


def spec_calm(level):
    sp = S('Calm Humanoid 30/%ds' % CONTROL_SECONDS, E('calmhumanoid', 30, CONTROL_SECONDS, 'target'))
    nuke = fire(fmag(level))
    return sp.name + ' + Fire', False, lambda mode: rules(gated(sp, one_cast('calmed_once', lambda f, p, t: t.calm_until <= f.t and gap(p, t) > 500)), r_cast(nuke), r_melee()), 'Calm ends combat once. Any damage to the target ends the calm, so it only buys the opening shot.'


def spec_demoralize(level):
    sp = S('Demoralize Humanoid 80/%ds' % CONTROL_SECONDS, E('demoralizehumanoid', 80, CONTROL_SECONDS, 'target'))
    nuke = fire(fmag(level))
    return sp.name + ' + Fire', False, lambda mode: rules(gated(sp, lambda f, p, t: t.flee_until <= f.t and gap(p, t) > 300), r_cast(nuke), r_melee()), 'Demoralize raises the Flee setting; an NPC with Flee 30 and a magnitude of at least 70 reaches 100 and runs away for the duration.'


def spec_frenzy(level):
    sp = S('Frenzy Humanoid 100/%ds' % CONTROL_SECONDS, E('frenzyhumanoid', 100, CONTROL_SECONDS, 'target'))
    nuke = fire(fmag(level))
    return sp.name + ' + Fire', False, lambda mode: rules(gated(sp, one_cast('frenzied')), r_cast(nuke), r_melee()), 'Frenzy raises the Fight setting. The opponent already fights, and OpenMW only starts aggression against the player and his allies, so nothing changes.'


SPELL_SPECS = [
    ('Fire nuke (reference)', spec_fire), ('Damage Health', spec_damage_health), ('Poison', spec_poison),
    ('Absorb Health', spec_absorb_health), ('Absorb Fatigue', spec_absorb_fatigue), ('Absorb Attribute (Strength)', spec_absorb_attribute),
    ('Damage Strength', attribute_tick_spec('str', 'Strength', False)), ('Damage Agility', attribute_tick_spec('agi', 'Agility', False)), ('Damage Speed', attribute_tick_spec('spd', 'Speed', True)),
    ('Drain Strength', attribute_drain_spec('str', 'Strength')), ('Drain Agility', attribute_drain_spec('agi', 'Agility')),
    ('Silence', spec_silence), ('Silence then Fire', spec_silence_nuke), ('Sound', spec_sound),
    ('Blind then Fire', spec_blind_nuke), ('Blind then dagger', spec_blind_dagger),
    ('Paralyze then dagger', spec_paralyze_dagger), ('Paralyze then Fire', spec_paralyze_nuke), ('Burden', spec_burden),
    ('Drain Fatigue then dagger', spec_drain_fatigue), ('Drain Fatigue then Fire', spec_drain_fatigue_nuke), ('Damage Fatigue', spec_damage_fatigue),
    ('Weakness to Fire then Fire', weakness_spec('weaknesstofire', 'Fire', lambda level: fire(fmag(level)), 'Fire')),
    ('Weakness to Shock then Shock', weakness_spec('weaknesstoshock', 'Shock', lambda level: shock(fmag(level)), 'Shock')),
    ('Weakness to Magicka then Damage Health', spec_weakness_magicka),
    ('Disintegrate Armor', spec_disintegrate_armor), ('Disintegrate Weapon', spec_disintegrate_weapon),
    ('Damage Skill (weapon)', spec_damage_skill), ('Drain Skill (weapon)', spec_drain_skill),
    ('Calm', spec_calm), ('Demoralize', spec_demoralize), ('Frenzy', spec_frenzy),
]


def add_spell_scenario(scenario_id, type_name, spec, level):
    title, hybrid, make_policy, note = spec(level)

    def build(mode, v=None):
        return spell_mage(mode, level), [[duel_target(mode, level, hybrid)]]

    def policy(mode, v=None):
        return make_policy(mode)
    add(id=scenario_id, title='L%d mage %s vs %s' % (level, title, 'spellsword' if hybrid else 'fighter'), level=level, build=build, policy=policy, limit=120, group=type_name, role='mage', kind='spell',
        story='An all-school Breton mage meets a same-level %s in the open at about 14 m. %s' % ('spellsword' if hybrid else 'fighter in the best gear the level can afford', note))


def spell_scenarios():
    next_id = 102
    for type_name, spec in SPELL_SPECS:
        for level in SPELL_LEVELS:
            add_spell_scenario(next_id, type_name, spec, level)
            next_id += 1


spell_scenarios()
