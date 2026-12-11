#!/usr/bin/env python3
"""Generate scripts/R3CommonLua/vanilla.lua: the base cost of every magic effect
in the masters the player spells were made for (Morrowind, Tribunal, Bloodmoon,
Patch for Purists, Tamriel_Data; later files win).

R3 - Spells Compensation and R3 - Enchantments Refill compare these with the
base costs the game has, so any mod that changes a base cost is handled.

Usage:
  python tools/spells/gen_vanilla_costs.py --dir D:/tes3conv
"""
from __future__ import annotations
import argparse
import os
import sys

MOD_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_common as gc  # noqa: E402

MASTERS = ["Morrowind.json", "Tribunal.json", "Bloodmoon.json", "Patch for Purists.json",
           "Tamriel_Data.json"]
OUT = os.path.join(MOD_DIR, "scripts", "R3CommonLua", "vanilla.lua")


def fmt(x: float) -> str:
    return str(int(x)) if float(x).is_integer() else repr(float(x))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=gc.DEFAULT_MASTER_DIR, help="tes3conv JSON folder")
    args = ap.parse_args()
    costs: dict[str, float] = {}
    for name in MASTERS:
        path = os.path.join(args.dir, name)
        if not os.path.exists(path):
            print(f"missing {path}", file=sys.stderr)
            continue
        for o in gc.read_records(path):
            if isinstance(o, dict) and o.get("type") == "MagicEffect":
                costs[o["effect_id"].lower()] = float(o["data"]["base_cost"])
    lines = [
        "local M = {}",
        "M.vanillaCosts = {",
    ]
    lines += [f'    ["{k}"] = {fmt(costs[k])},' for k in sorted(costs)]
    lines += ["}", "return M", ""]
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    print(f"{OUT}: {len(costs)} effects")
    return 0


if __name__ == "__main__":
    sys.exit(main())
