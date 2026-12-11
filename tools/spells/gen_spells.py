#!/usr/bin/env python3
"""Generate the player spell list for R3 - Spells Compensation.

Lists every spell (spell_type Spell) the player can get in the full TR load
order, found by find_spell_sources.py:
- buyable:  a spell merchant (NPC offering spells) knows it
- book:     a script attached to a book runs Player->AddSpell
- dialogue: a dialogue result runs Player->AddSpell
- script:   another mwscript runs Player->AddSpell (activators, items, quests)
Powers, abilities, curses and diseases are left out.

Writes the lowercase id list to scripts/R3CommonLua/spells.lua, shared by both
spell plugins (shipped together, each still works on its own).

The R3 base costs are not generated: they live in scripts/R3CoreLua/data.lua (effects).

Usage:
  python tools/spells/gen_spells.py --dir D:/tes3conv
"""
from __future__ import annotations
import argparse
import json
import os
import sys

MOD_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import find_spell_sources as fss  # noqa: E402
import gen_common as gc  # noqa: E402

OUTPUTS = [
    os.path.join(MOD_DIR, "scripts", "R3CommonLua", "spells.lua"),
]
KINDS = ("buyable", "book", "dialogue", "script")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=gc.DEFAULT_MASTER_DIR, help="tes3conv JSON folder")
    args = ap.parse_args()

    spells, got, _, _ = fss.collect(args.dir)
    ids = sorted(s for s in got if spells[s]["data"].get("spell_type") == "Spell")
    counts = {k: sum(1 for s in ids if k in got[s]) for k in KINDS}
    only = sum(1 for s in ids if "buyable" not in got[s])
    for out in OUTPUTS:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write("return {\n")
            for i in ids:
                f.write(f"    {json.dumps(i)},\n")
            f.write("}\n")
        print(f"{out}: {len(ids)} spells")
    print(f"by source {counts}, not buyable {only}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
