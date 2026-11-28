#!/usr/bin/env python3
"""List what R3 - Spells & Enchantments Rounding changes.

The plugin is in TODO (docs/TODO/R3 - Spells & Enchantments Rounding/: rules,
code and .omwscripts file). Simulates its rule
over the masters (full Tamriel Rebuilt
load order, later files win): the player spells in scripts/R3CommonLua/spells.lua
and every enchantment. Costs use the masters' (vanilla) base costs.
Writes docs/generated/Spells-Enchantments-Rounding.md (generated, not committed).

Usage:
  python tools/gen_rounding_doc.py --dir D:/tes3conv
"""
from __future__ import annotations
import argparse
import math
import os
import re
import sys

MOD_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_common as gc  # noqa: E402

MASTERS = ["Morrowind.json", "Tribunal.json", "Bloodmoon.json", "Patch for Purists.json",
           "Tamriel_Data.json", "TR_Mainland.json", "TR_Factions.json", "Cyr_Main.json",
           "Sky_Main.json"]
SPELLS_LUA = os.path.join(MOD_DIR, "scripts", "R3CommonLua", "spells.lua")
OUT = os.path.join(MOD_DIR, "docs", "generated", "Spells-Enchantments-Rounding.md")
ITEM_TYPES = {"Weapon", "Armor", "Clothing", "Book"}
ENCH_TYPES = {"CastOnce": "Once", "CastOnStrike": "Strike", "CastWhenUsed": "Used",
              "ConstantEffect": "Constant"}


def lua_round(x: float) -> int:
    return math.floor(x + 0.5)


def round5(m: int) -> int:
    if m <= 1:
        return m
    if m < 5:
        return 1 if m <= 2 else 5
    return lua_round(m / 5) * 5


def effect_cost(e: dict, mn: int, mx: int, base: float, is_spell: bool) -> float:
    fx = e["magic_effect"]
    if not gc.effect_uses_magnitude(fx):
        mn = mx = 1
    elif is_spell:
        mn, mx = max(1, mn), max(1, mx)
    d = max(1, e["duration"]) if gc.effect_uses_duration(fx) else 1
    x = max(0.0, 0.5 * (mn + mx) * 0.1 * base * d + 0.05 * e["area"] * base)
    return x * 1.5 if e["range"] == "OnTarget" else x


def effect_name(e: dict) -> str:
    name = gc.split_camel(e["magic_effect"])
    for k in ("attribute", "skill"):
        v = e.get(k)
        if v and v != "None":
            return f"{name}: {gc.split_camel(v)}"
    return name


def mag(a: int, b: int) -> str:
    return str(a) if a == b else f"{a}-{b}"


def simulate(rec: dict, base: dict, is_spell: bool):
    """Return (rows, old_cost, new_cost) or None when nothing is rounded."""
    rows, old, new, touched = [], 0.0, 0.0, False
    for e in rec.get("effects") or []:
        a, b = e["min_magnitude"], e["max_magnitude"]
        cost = base.get(e["magic_effect"].lower(), 0.0)
        old += effect_cost(e, a, b, cost, is_spell)
        na, nb = a, b
        if gc.effect_uses_magnitude(e["magic_effect"]) and a != b:
            na, nb = round5(a), round5(b)
        if (na, nb) != (a, b):
            touched = True
            rows.append((effect_name(e), f"{mag(a, b)} -> {mag(na, nb)}"))
        else:
            rows.append((effect_name(e), mag(a, b)))
        new += effect_cost(e, na, nb, cost, is_spell)
    return (rows, old, new) if touched else None


def table(head, rows, right):
    w = [max(len(head[i]), *(len(r[i]) for r in rows)) for i in range(len(head))]

    def line(cells):
        return "| " + " | ".join(c.rjust(w[i]) if i in right else c.ljust(w[i])
                                 for i, c in enumerate(cells)) + " |"

    sep = "|" + "|".join(("-" * (w[i] + 1) + ":") if i in right else ("-" * (w[i] + 2))
                         for i in range(len(head))) + "|"
    return [line(head), sep] + [line(r) for r in rows]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=gc.DEFAULT_MASTER_DIR, help="tes3conv JSON folder")
    args = ap.parse_args()
    ids = set(re.findall(r'^    "(.+)",$', open(SPELLS_LUA, encoding="utf-8").read(), re.M))
    base: dict[str, float] = {}
    spells: dict[str, dict] = {}
    enchs: dict[str, dict] = {}
    items: dict[str, dict] = {}
    gmst: dict[str, float] = {}
    for m in MASTERS:
        path = os.path.join(args.dir, m)
        if not os.path.exists(path):
            print(f"missing {path}", file=sys.stderr)
            continue
        print(f"reading {m}", file=sys.stderr)
        for o in gc.read_records(path):
            if not isinstance(o, dict):
                continue
            t = o.get("type")
            if t == "MagicEffect":
                base[o["effect_id"].lower()] = float(o["data"]["base_cost"])
            elif t == "Spell" and o["id"].lower() in ids:
                spells[o["id"].lower()] = o
            elif t == "Enchanting":
                enchs[o["id"].lower()] = o
            elif t in ITEM_TYPES and o.get("enchanting"):
                items[o["id"].lower()] = o
            elif t == "GameSetting" and o.get("id") == "fEffectCostMult":
                gmst["fEffectCostMult"] = float(o["value"]["data"])
    mult = gmst.get("fEffectCostMult", 0.5)
    used_by: dict[str, list[str]] = {}
    for o in items.values():
        used_by.setdefault(o["enchanting"].lower(), []).append(o.get("name") or o["id"])

    out = ["# R3 - Spells & Enchantments Rounding: Results", "",
           "What R3 - Spells & Enchantments Rounding changes in the full Tamriel Rebuilt",
           "load order (vanilla, Tamriel Data, Tamriel Rebuilt, Project Cyrodiil, Skyrim:",
           "Home of the Nords). Generated by `tools/gen_rounding_doc.py`. Costs use the",
           "masters' base costs. Autocalc records: the engine computes the cost from the",
           "rounded magnitudes (shown for reference). Fixed records: the stored cost (and",
           "for enchantments the charge) is rescaled by the formula ratio.", ""]

    # Spells
    rows = []
    n_spells = 0
    for sid in sorted(spells, key=lambda s: (spells[s].get("name") or s).lower()):
        s = spells[sid]
        r = simulate(s, base, True)
        if not r:
            continue
        n_spells += 1
        eff, old, new = r
        auto = "AUTO_CALCULATE" in str(s["data"].get("flags", ""))
        if auto:
            cost = f"{lua_round(old * mult)} -> {lua_round(new * mult)} (auto)"
        else:
            c0 = s["data"]["cost"]
            c1 = max(1, lua_round(c0 * new / old)) if old > 0 and c0 > 0 else c0
            cost = str(c0) if c0 == c1 else f"{c0} -> {c1}"
        for i, (name, m) in enumerate(eff):
            rows.append([(s.get("name") or sid) if i == 0 else "", f"`{s['id']}`" if i == 0 else "",
                         name, m, cost if i == 0 else ""])
    out += ["-" * 60, "", f"## Spells ({n_spells})", ""]
    out += table(["Spell", "ID", "Effect", "Magnitude", "Cost"], rows, {3, 4}) if rows else ["None."]
    out.append("")

    # Enchantments
    groups: dict[str, list] = {}
    counts: dict[str, int] = {}
    for eid in sorted(enchs):
        o = enchs[eid]
        r = simulate(o, base, False)
        if not r:
            continue
        eff, old, new = r
        d = o["data"]
        kind = ENCH_TYPES.get(d["enchant_type"], d["enchant_type"])
        auto = "AUTO_CALCULATE" in str(d.get("flags", ""))
        if auto:
            cost = f"{lua_round(old * mult)} -> {lua_round(new * mult)} (auto)"
            charge = "auto"
        else:
            def sc(v):
                return max(1, lua_round(v * new / old)) if old > 0 and v > 0 else v
            c0, h0 = d["cost"], d["max_charge"]
            c1, h1 = sc(c0), sc(h0)
            cost = str(c0) if c0 == c1 else f"{c0} -> {c1}"
            charge = str(h0) if h0 == h1 else f"{h0} -> {h1}"
        names = sorted(set(used_by.get(eid, [])))
        shown = ", ".join(names[:3]) + (f" (+{len(names) - 3})" if len(names) > 3 else "")
        counts[kind] = counts.get(kind, 0) + 1
        for i, (name, m) in enumerate(eff):
            groups.setdefault(kind, []).append([
                f"`{o['id']}`" if i == 0 else "", shown if i == 0 else "", name, m,
                cost if i == 0 else "", charge if i == 0 else ""])
    total = sum(counts.values())
    out += ["-" * 60, "", f"## Enchantments ({total})", "",
            "Items: weapons, armor, clothing and books (scrolls) with the enchantment.", ""]
    for kind, title in (("Used", "Cast When Used"), ("Strike", "Cast When Strikes"),
                        ("Once", "Cast Once (scrolls)"), ("Constant", "Constant Effect")):
        rows = groups.get(kind, [])
        out += [f"### {title} ({counts.get(kind, 0)})", ""]
        out += table(["Enchantment", "Items", "Effect", "Magnitude", "Cost", "Charge"],
                     rows, {3, 4, 5}) if rows else ["None."]
        out.append("")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out).rstrip("\n") + "\n")
    print(f"{OUT}: {n_spells} spells, {total} enchantments {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
