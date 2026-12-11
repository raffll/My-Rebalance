"""R3 combat simulator: time-stepped fights, vanilla against R3, Monte Carlo.

Run from this folder with Python 3.10+ (py cli.py ...).

  py cli.py --list
  py cli.py --scenario 11 --mode all --runs 2000 --log
  py cli.py --all --mode all --runs 500
  py cli.py --json extra_scenarios.json --scenario 100 --mode both
  py cli.py --compute results.json --mode all --runs 2000
  py verify.py

Modes (the three columns of every comparison):
  vanilla   vanilla base costs, health gain 0.1, Mage sign 0.5, Atronach absorption 50, shield multiplier 0.1, walk speed x1, vanilla potions
  r3costs   R3 effect base costs only, everything else vanilla
  r3        every R3 default: R3 base costs, health gain 0.05, Mage sign 1.0, Atronach absorption 25, shield multiplier 1, walk speed x1.25, R3 potions
--mode accepts vanilla|r3costs|r3|both|all (both = vanilla and r3, all = the three modes).
Every mode plays the identical tactic of a scenario. The tactic is picked once by playing the vanilla mode, never per mode.
--variant none|mana|both: none gives nobody potions, mana lets caster players drink Restore Magicka potions (6 Standard potions,
vanilla 10/5 s or R3 4/12 s). Fighters, archers and thieves never drink. Default both (mana only runs for casters).
--log prints one representative fight second by second. --compute writes full results to a JSON file
(write it outside the repo, for example in %TEMP%).

Data sources read at runtime:
  scripts/R3CommonLua/vanilla.lua   vanilla effect base costs
  scripts/R3CoreLua/data.lua        R3 effect base costs, health gain, elemental shield multiplier, walk speed
  C:/OMEN/Morrowind/tes3conv/*.json weapons, armor, creatures, spells, effects (set TES3CONV_DIR to change)
Set R3_MOD_DIR to read the Lua files from another checkout. The master data is cached in the system temp
folder (r3-combat-sim-cache), never in the repo.

Files: data.py (costs, profiles, records), sim.py (fight engine), chars.py (builds, spell helpers, tactics rules),
run.py (Monte Carlo), scen_*.py (scenario tables), jsonscen.py (JSON scenarios), verify.py (formula checks).
JSON scenarios: a list of objects with id, title, level, player {kind mage|fighter|archer, race, level, weapon,
armor, shield, bow, ammo, weapon_skill}, spells [{name, effect, mag, dur, range, area}], policy nuke|melee|shoot,
enemies [{creature, count, x, spacing, shield}].
"""
import sys
sys.dont_write_bytecode = True
import argparse, json
from multiprocessing import Pool
import data
from run import *
import scen_7
import scen_a
from jsonscen import load

SC = scen_a.SC
MODE_CHOICES = {'vanilla': ['vanilla'], 'r3costs': ['r3costs'], 'r3': ['r3'], 'both': ['vanilla', 'r3'], 'all': list(data.MODES)}
VARIANT_CHOICES = {'none': ['none'], 'mana': ['mana'], 'both': list(VARIANTS)}
LOG_LIMIT = 30


def find(sid):
    return [s for s in SC if s['id'] == sid][0]


def describe_player(p):
    return {'name': p.name, 'level': p.level, 'attrs': {k: round(v) for k, v in p.attrs.items()}, 'hp': p.maxhp, 'mag': round(p.maxmag), 'fat': round(p.maxfat), 'ar': round(p.armor_rating()),
            'weapon': p.weapon['id'] if p.weapon else None, 'abil': {k: v for k, v in p.perm.items()}, 'kit': getattr(p, 'kit', None), 'caster': p.caster}


def describe_enemy(a):
    atk = None
    if a.creature:
        atk = '%d-%d' % (a.attacks[0][0], a.attacks[0][1])
    elif a.weapon:
        atk = '%s %d-%d' % (a.weapon['id'], a.weapon['min'], a.weapon['max'])
    return {'name': a.name, 'hp': a.maxhp, 'ar': round(a.armor_rating()), 'attack': atk, 'mag': round(a.maxmag), 'abil': {k: v for k, v in a.perm.items() if v},
            'spells': [sp.name for sp, _ in a.ai], 'x': round(a.x), 'y': round(a.y)}


def spell_table(sc, label, modes):
    from sim import Fight, Spell
    p, stages = sc['build']('vanilla', None)
    enemy_spells = {id(sp) for stage in stages for a in stage for sp, _ in a.ai}
    Spell.registry = {}
    f = Fight('vanilla', [p] + stages[0], 1, False, limit=sc.get('limit', 150))
    f.sneak_ready = sc.get('sneak', False)
    f.run(policy_for(sc, 'vanilla', label))
    spells = [sp for key, sp in Spell.registry.items() if key not in enemy_spells]
    Spell.registry = None
    rows = []
    for sp in spells:
        row = {'name': sp.name, 'cost': {}, 'chance': {}}
        for mode in modes:
            pm, _ = sc['build'](mode, None)
            row['cost'][mode] = sp.cost(mode)
            row['chance'][mode] = round(Fight(mode, [pm], 1).cast_chance(pm, sp))
        rows.append(row)
    return rows


def shorten(lines):
    if len(lines) <= LOG_LIMIT:
        return lines
    head = LOG_LIMIT * 2 // 3
    tail = LOG_LIMIT - head
    return lines[:head] + ['   ... (%d lines omitted)' % (len(lines) - LOG_LIMIT)] + lines[-tail:]


def evaluate(args):
    sid, runs, modes, variants, want_log = args
    sc = find(sid)
    label = choose_label(sc)
    out = {'id': sid, 'title': sc['title'], 'level': sc.get('level'), 'story': sc.get('story', ''), 'duel': sc.get('duel', False), 'crawl': sc.get('crawl', False),
           'group': sc.get('group'), 'role': sc.get('role'), 'kind': sc.get('kind'), 'tactic': label, 'caster': is_caster(sc), 'results': {}, 'spells': spell_table(sc, label, modes) if want_log else []}
    for variant in variants_of(sc):
        if variant not in variants:
            continue
        out['results'][variant] = {}
        for mode in modes:
            pol = policy_for(sc, mode, label)
            res = mc(sc, mode, runs, pol, variant)
            entry = {'summary': summarize(res)}
            if want_log and variant == 'none':
                rep = representative(sc, mode, res, pol, variant)
                entry['log'] = shorten(rep['lines'])
                entry['rep'] = {k: rep[k] for k in ('outcome', 't', 'hp', 'hp0', 'mag', 'mag0')}
                p, stages = sc['build'](mode, None)
                entry['player'] = describe_player(p)
                entry['enemies'] = [describe_enemy(a) for a in stages[0]] if len(stages) == 1 else [[describe_enemy(a) for a in st] for st in stages]
            out['results'][variant][mode] = entry
    return out


def line(summ, label, tactic):
    return '%-8s win %5.1f%% dead %5.1f%% stall %5.1f%% median-ttk %s median-hp-lost %5.1f%% median-magicka-spent %.0f of %.0f  tactic=%s' % (
        label, summ['win'], summ['dead'], summ['stall'], '-' if summ['ttk'] is None else '%.1fs' % summ['ttk'], summ['hplost'], summ['spent'], summ['mag0'], tactic)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--scenario', type=int, nargs='*')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--mode', choices=list(MODE_CHOICES), default='all')
    ap.add_argument('--variant', choices=list(VARIANT_CHOICES), default='both')
    ap.add_argument('--runs', type=int, default=2000)
    ap.add_argument('--log', action='store_true', help='print one representative fight second by second')
    ap.add_argument('--json', help='extra scenarios JSON file')
    ap.add_argument('--compute', help='write full results JSON for the report writer')
    a = ap.parse_args()
    if a.json:
        load(a.json, SC)
    if a.list:
        for s in sorted(SC, key=lambda s: s['id']):
            print('%3d  L%-2s %s' % (s['id'], s.get('level'), s['title']))
        return
    modes = MODE_CHOICES[a.mode]
    variants = VARIANT_CHOICES[a.variant]
    ids = sorted(s['id'] for s in SC) if (a.all or a.compute) else (a.scenario or [])
    if not ids:
        ap.error('give --scenario IDS, --all, --list or --compute FILE')
    want_log = a.log or bool(a.compute)
    jobs = [(i, a.runs, modes, variants, want_log) for i in ids]
    if len(jobs) > 1:
        with Pool() as pool:
            outs = list(pool.imap(evaluate, jobs, chunksize=1))
    else:
        outs = [evaluate(jobs[0])]
    if a.compute:
        json.dump(outs, open(a.compute, 'w'))
        print('wrote', a.compute)
        return
    for o in outs:
        print('S%02d L%s %s [tactic: %s]' % (o['id'], o['level'], o['title'], o['tactic']))
        for variant, by_mode in o['results'].items():
            for m in modes:
                e = by_mode[m]
                print('  %-4s ' % variant + line(e['summary'], m, o['tactic']))
                if a.log and 'log' in e:
                    print('\n'.join('    ' + l for l in e['log']))


if __name__ == '__main__':
    main()
