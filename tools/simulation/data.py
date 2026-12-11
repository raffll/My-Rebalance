import json, os, re, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
TES3CONV_DIR = os.environ.get('TES3CONV_DIR', r'C:\OMEN\Morrowind\tes3conv')
CACHE_DIR = os.path.join(tempfile.gettempdir(), 'r3-combat-sim-cache')
SLIM = os.path.join(CACHE_DIR, 'slim.json')


def build():
    d = []
    for name in ('Morrowind', 'Tribunal', 'Bloodmoon'):
        d += json.load(open(os.path.join(TES3CONV_DIR, name + '.json'), encoding='utf-8'))
    out = {'effects': {}, 'weapons': {}, 'armors': {}, 'creatures': {}, 'spells': {}}
    for r in d:
        t = r['type']
        if t not in ('MagicEffect', 'Weapon', 'Armor', 'Creature', 'Spell'):
            continue
        i = r.get('id', '').lower()
        if t == 'MagicEffect':
            out['effects'][r['effect_id'].lower()] = {'base': r['data']['base_cost'], 'school': r['data']['school']}
        elif t == 'Weapon':
            out['weapons'][i] = r['data']
        elif t == 'Armor':
            out['armors'][i] = r['data']
        elif t == 'Creature':
            out['creatures'][i] = {'name': r['name'], 'spells': [s.lower() for s in r['spells']], 'data': r['data'], 'ai': r['ai_data']}
        elif t == 'Spell':
            out['spells'][i] = {'effects': r['effects'], 'cost': r['data']['cost'], 'flags': r['data']['flags'], 'type': r['data']['spell_type'], 'name': r['name']}
    os.makedirs(CACHE_DIR, exist_ok=True)
    json.dump(out, open(SLIM, 'w'))


if not os.path.exists(SLIM):
    build()
DB = json.load(open(SLIM))

MOD_DIR = os.environ.get('R3_MOD_DIR', os.path.abspath(os.path.join(HERE, '..', '..')))


def _lua_numbers(text):
    return {k.lower(): float(v) for k, v in re.findall(r'\["(\w+)"\]\s*=\s*(-?[\d.]+)', text)}


def load_mod_settings():
    core = open(os.path.join(MOD_DIR, 'scripts', 'R3CoreLua', 'data.lua'), encoding='utf-8').read()
    van = open(os.path.join(MOD_DIR, 'scripts', 'R3CommonLua', 'vanilla.lua'), encoding='utf-8').read()
    block = core[core.index('M.effects = {'):]
    block = block[:block.index('}')]
    shield = re.search(r'fElementalShieldMult\s*=\s*([\d.]+)', core)
    health = re.search(r"M\.healthGain\s*=\s*\{[^}]*p50\s*=\s*([\d.]+)", core)
    speed = re.search(r"plus25\s*=\s*([\d.]+)", core)
    return {
        'vanilla_costs': _lua_numbers(van),
        'r3_costs': _lua_numbers(block),
        'shield_mult': float(shield.group(1)) if shield else 0.1,
        'health_mult': float(health.group(1)) if health else 0.1,
        'speed_mult': float(speed.group(1)) if speed else 1.0,
    }


MOD = load_mod_settings()
R3_EFFECTS = MOD['r3_costs']


MODES = ('vanilla', 'r3costs', 'r3')
UNITS_PER_FOOT = 22
VANILLA_PROFILE = {'costs': 'vanilla', 'health_mult': 0.1, 'speed_mult': 1.0, 'shield_mult': 0.1, 'mage_sign': 0.5, 'atronach_absorb': 50, 'potions': 'van'}


def profile(mode):
    if mode == 'vanilla':
        return dict(VANILLA_PROFILE)
    if mode == 'r3costs':
        return dict(VANILLA_PROFILE, costs='r3')
    if mode == 'r3':
        return {'costs': 'r3', 'health_mult': MOD['health_mult'], 'speed_mult': MOD['speed_mult'], 'shield_mult': MOD['shield_mult'], 'mage_sign': 1.0, 'atronach_absorb': 25, 'potions': 'r3'}
    raise ValueError('unknown mode ' + mode)


def base_costs(mode):
    costs = {k: v['base'] for k, v in DB['effects'].items()}
    costs.update(MOD['vanilla_costs'])
    if profile(mode)['costs'] == 'r3':
        costs.update(R3_EFFECTS)
    return costs


NO_MAGNITUDE = {'paralyze', 'silence', 'invisibility', 'levitate', 'waterbreathing', 'waterwalking', 'summonscamp'}
NO_DURATION = {'restorehealth_never'}
APPLIED_ONCE = {'burden', 'drainattribute', 'drainhealth', 'drainmagicka', 'drainfatigue', 'drainskill', 'weaknesstofire', 'weaknesstofrost', 'weaknesstoshock', 'weaknesstomagicka',
                'weaknesstocommondisease', 'weaknesstoblightdisease', 'weaknesstocorprusdisease', 'weaknesstopoison', 'weaknesstonormalweapons', 'paralyze', 'silence', 'blind', 'sound',
                'calmhumanoid', 'calmcreature', 'frenzyhumanoid', 'frenzycreature', 'demoralizehumanoid', 'demoralizecreature', 'rallyhumanoid', 'rallycreature', 'absorbattribute',
                'absorbskill', 'invisibility', 'chameleon', 'sanctuary', 'levitate', 'jump', 'feather', 'slowfall'}
RANGE_TARGET = 'target'
RANGE_SELF = 'self'
RANGE_TOUCH = 'touch'


def spell_cost_effects(effects, costs, method):
    total = 0.0
    for e in effects:
        eid = e['id']
        base = costs[eid]
        mn, mx = e['mag']
        dur = e.get('dur', 1)
        area = e.get('area', 0)
        has_mag = eid not in NO_MAGNITUDE
        mn = mn if has_mag else 1
        mx = mx if has_mag else 1
        if method in ('player', 'game'):
            mn = max(1, mn)
            mx = max(1, mx)
        if eid not in APPLIED_ONCE:
            dur = max(1, dur)
        off = 1 if method == 'player' else 0
        min_area = 1 if method == 'player' else 0
        x = 0.5 * (mn + mx) * 0.1 * base * (off + dur) + 0.05 * max(min_area, area) * base
        x *= 0.5
        if e.get('range', RANGE_TARGET) == RANGE_TARGET:
            x *= 1.5
        total += x
    return total


def weapon(wid):
    w = DB['weapons'][wid]
    best = max((w['chop_max'], w['chop_min']), (w['slash_max'], w['slash_min']), (w['thrust_max'], w['thrust_min']))
    return {'id': wid, 'min': best[1], 'max': best[0], 'speed': w['speed'], 'weight': w['weight'], 'reach': w['reach'],
            'type': w['weapon_type'], 'flags': w['flags'], 'range': 'bow' in w['weapon_type'].lower(), 'health': w['health']}


WEIGHT = {'Cuirass': 0.3, 'Helmet': 0.1, 'Greaves': 0.1, 'Boots': 0.1, 'Shield': 0.1, 'LPauldron': 0.1, 'RPauldron': 0.1, 'LGauntlet': 0.05, 'RGauntlet': 0.05, 'LBracer': 0.05, 'RBracer': 0.05}
CLASS_BY_TOKEN = {'chitin': 'light', 'netch': 'light', 'glass': 'light', 'bonemold': 'medium', 'imperial': 'medium', 'nordic': 'medium', 'iron': 'heavy', 'steel': 'heavy', 'orcish': 'heavy', 'dwemer': 'heavy', 'dwarven': 'heavy', 'ebony': 'heavy', 'daedric': 'heavy', 'indoril': 'medium', 'templar': 'heavy', 'fur': 'medium', 'bear': 'medium', 'wolf': 'medium', 'redoran': 'medium', 'silver': 'medium', 'leather': 'light', 'cloth': 'light'}
ALL_SLOTS = ['Cuirass', 'Helmet', 'Greaves', 'Boots', 'Shield', 'LPauldron', 'RPauldron', 'LGauntlet', 'RGauntlet']


def armor_class(aid):
    for tok, c in CLASS_BY_TOKEN.items():
        if tok in aid:
            return c
    return 'medium'


def armor_rating(pieces, skills):
    unarmored = skills.get('unarmored', 0)
    covered = {}
    weight = 0.0
    for aid in pieces:
        a = DB['armors'][aid]
        slot = a['armor_type']
        if slot in ('LBracer', 'RBracer'):
            slot = 'LGauntlet' if slot == 'LBracer' else 'RGauntlet'
        cls = armor_class(aid)
        sk = skills.get(cls, 0)
        covered[slot] = a['armor_rating'] * sk / 30.0
        weight += a['weight']
    total = 0.0
    for slot in ALL_SLOTS:
        w = WEIGHT[slot]
        if slot in covered:
            total += w * covered[slot]
        else:
            total += w * (0.1 * unarmored) * (0.065 * unarmored)
    return total, weight


def set_pieces(material, shield=None, slots=None):
    names = {
        'Cuirass': ['cuirass'], 'Helmet': ['helm', 'closed helm', 'helmet'], 'Greaves': ['greaves'], 'Boots': ['boots'],
        'LPauldron': ['pauldron - left', 'left pauldron'], 'RPauldron': ['pauldron - right', 'right pauldron'],
        'LGauntlet': ['gauntlet_left', 'guantlet - left', 'gauntlet - left', 'left gauntlet', 'bracer_left', 'left_gauntlet'],
        'RGauntlet': ['gauntlet_right', 'guantlet - right', 'gauntlet - right', 'right gauntlet', 'bracer_right', 'right_gauntlet'],
    }
    out = []
    ids = list(DB['armors'].keys())
    for slot in ALL_SLOTS:
        if slot == 'Shield':
            continue
        if slots and slot not in slots:
            continue
        found = None
        for i in ids:
            if material not in i:
                continue
            if DB['armors'][i]['armor_type'] == slot or (slot in ('LGauntlet', 'RGauntlet') and DB['armors'][i]['armor_type'] == slot.replace('Gauntlet', 'Bracer')):
                if slot == 'Helmet' and 'helm' not in i:
                    continue
                found = i
                break
        if found:
            out.append(found)
    if shield:
        out.append(shield)
    return out


def armor_parts(pieces):
    parts = {}
    for aid in pieces:
        record = DB['armors'][aid]
        slot = record['armor_type']
        if slot in ('LBracer', 'RBracer'):
            slot = 'LGauntlet' if slot == 'LBracer' else 'RGauntlet'
        parts[slot] = {'id': aid, 'rating': record['armor_rating'], 'cls': armor_class(aid), 'health': record['health'], 'cond': float(record['health'])}
    return parts
