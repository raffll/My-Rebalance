import json
import data
from chars import *
from sim import E, Spell
from scen_a import fighter, archer, mage_pc, fmag


def load(path, sc_list):
    for spec in json.load(open(path, encoding='utf-8')):
        sc_list.append(make(spec))


def make(spec):
    pl = spec['player']
    spells = [Spell(s['name'], [E(s['effect'], s['mag'], s.get('dur', 1), s.get('range', 'target'), s.get('area', 0))]) for s in spec.get('spells', [])]

    def build(mode, v=None):
        k = pl['kind']
        if k == 'mage':
            p = mage_pc(mode, pl['level'], race=pl.get('race', 'breton'))
        elif k == 'archer':
            p = archer(mode, pl['level'], pl.get('bow', 'long bow'), pl.get('ammo', 'iron arrow'), data.set_pieces(pl.get('armor', 'netch')))
        else:
            p = fighter(mode, pl['level'], pl.get('weapon', 'steel longsword'), data.set_pieces(pl.get('armor', 'iron')), pl.get('shield'), race=pl.get('race', 'nord'),
                        wskill=pl.get('weapon_skill', 'longblade'))
        en = []
        for e in spec['enemies']:
            for i in range(e.get('count', 1)):
                en.append(creature(e['creature'], e.get('x', 800) + i * e.get('spacing', 80), '%s %d' % (e['creature'], i + 1), shield=e.get('shield', 0)))
        return p, [en]

    def tact(mode):
        pol = spec.get('policy', 'melee')
        if pol == 'nuke' and spells:
            return [('nuke', rules(r_cast(spells[0]), r_melee()))]
        if pol == 'shoot':
            return [('shoot', rules(r_shoot(), r_melee()))]
        return [('melee', rules(r_melee()))]
    return dict(id=spec['id'], title=spec['title'], story=spec.get('story', ''), level=spec.get('level', pl['level']), build=build, tactics=tact, limit=spec.get('limit', 150))
