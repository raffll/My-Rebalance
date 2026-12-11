import statistics
import data
from sim import Fight
from chars import MANA_POTION, MANA_POTION_SUPPLY, with_mana_potions

MODES = data.MODES
VARIANTS = ('none', 'mana')
BASELINE_MODE = 'vanilla'


def policy_for(sc, mode, label=None):
    options = tactics(sc, mode)
    if label is None:
        return options[0][1]
    return dict(options)[label]


def tactics(sc, mode):
    if 'tactics' in sc:
        return sc['tactics'](mode)
    return [('default', sc['policy'](mode, None))]


def is_caster(sc):
    p, _ = sc['build']('vanilla', None)
    return p.caster


def variants_of(sc):
    return VARIANTS if is_caster(sc) else VARIANTS[:1]


def apply_variant(p, variant):
    p.potions = {}
    if variant == 'mana' and p.caster:
        p.potions = {MANA_POTION: MANA_POTION_SUPPLY}


def run_once(sc, mode, seed, log=False, pol=None, variant='none'):
    p, stages = sc['build'](mode, None)
    apply_variant(p, variant)
    if pol is None:
        pol = policy_for(sc, mode)
    if variant == 'mana' and p.caster:
        pol = with_mana_potions(pol)
    total_t = 0.0
    outcome = 'win'
    lines = []
    cleared = 0
    for i, en in enumerate(stages):
        p.effects = []
        p.act = None
        p.paralyzed_until = 0
        p.x = 0.0
        p.y = 0.0
        actors = [p] + en
        f = Fight(mode, actors, seed * 7919 + i * 31 + 1, log, limit=sc.get('limit', 150.0))
        f.sneak_ready = sc.get('sneak', False)
        if i > 0 and sc.get('between'):
            note = sc['between'](p, mode, i)
            if log and note:
                lines.append('--- ' + note)
        if log and len(stages) > 1:
            lines.append('--- fight %d: %s' % (i + 1, ', '.join(a.name for a in en)))
        won = f.run(pol)
        total_t += f.t
        if log:
            lines += f.logl
        if p.dead:
            outcome = 'dead'
            break
        if not won:
            outcome = 'stall'
            break
        cleared += 1
    return {'outcome': outcome, 't': total_t, 'hp': max(0.0, p.hp), 'hp0': p.start_hp, 'mag': p.mag, 'mag0': p.start_mag, 'drank': p.drank, 'spent': p.spent,
            'casts': p.cast_count, 'fails': p.fail_count, 'lines': lines, 'int': p.attrs['int'], 'kills': p.kills, 'cleared': cleared, 'nstages': len(stages),
            'enemies_left': sum(1 for a in actors if a.team == 'e' and not a.dead)}


def mc(sc, mode, n, pol=None, variant='none'):
    return [run_once(sc, mode, s, False, pol, variant) for s in range(n)]


def score(res):
    n = len(res)
    win = sum(1 for r in res if r['outcome'] == 'win') / n * 100.0
    hp = statistics.mean([100.0 * (1 - r['hp'] / r['hp0']) for r in res])
    prog = statistics.mean([r['cleared'] / r['nstages'] for r in res]) * 10.0
    return win - 0.2 * hp + prog


def choose_label(sc, n=150):
    best = None
    for label, pol in tactics(sc, BASELINE_MODE):
        res = mc(sc, BASELINE_MODE, n, pol, 'none')
        value = score(res)
        if best is None or value > best[0] + 1e-9:
            best = (value, label)
    return best[1]


def summarize(res):
    n = len(res)
    wins = [r for r in res if r['outcome'] == 'win']
    dead = [r for r in res if r['outcome'] == 'dead']
    return {
        'n': n,
        'win': 100.0 * len(wins) / n,
        'dead': 100.0 * len(dead) / n,
        'stall': 100.0 * (n - len(wins) - len(dead)) / n,
        'ttk': statistics.median([r['t'] for r in wins]) if wins else None,
        'hplost': statistics.median([100.0 * (1 - r['hp'] / r['hp0']) for r in res]),
        'mag': statistics.median([r['mag'] for r in res]),
        'mag0': res[0]['mag0'],
        'spent': statistics.median([r['spent'] for r in res]),
        'casts': statistics.mean([r['casts'] for r in res]),
        'fails': statistics.mean([r['fails'] for r in res]),
        'hp0': res[0]['hp0'],
        'drank': statistics.mean([r['drank'] for r in res]),
        'int': res[0]['int'],
        'cleared': statistics.median([r['cleared'] for r in res]),
        'nstages': res[0]['nstages'],
        'enemies_left': statistics.mean([r['enemies_left'] for r in res]),
    }


def representative(sc, mode, res, pol=None, variant='none'):
    outs = [r['outcome'] for r in res]
    modal = max(set(outs), key=outs.count)
    cand = [(i, r) for i, r in enumerate(res) if r['outcome'] == modal]
    med = statistics.median([r['t'] for _, r in cand])
    i = min(cand, key=lambda ir: abs(ir[1]['t'] - med))[0]
    return run_once(sc, mode, i, True, pol, variant)
