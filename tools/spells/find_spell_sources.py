#!/usr/bin/env python3
"""List how the player can get each spell in the Tamriel Rebuilt load order.

Sources:
- buyable: a spell merchant (AI service OFFERS_SPELLS) has it in its spell list
- book:    a script that runs `Player->AddSpell` is attached to a book
- script:  any other script with `Player->AddSpell` (activators, NPCs, global
           scripts started by quests), with the objects that use it
- dialogue: a dialogue result with `Player->AddSpell` (quests, trainers' gifts)

A separate list shows which of those spells creatures also know.

Only records of spell_type Spell or Power are listed. Later files in the load
order override earlier ones (by record id, case-insensitive), as in the game.

Usage:
    python tools/spells/find_spell_sources.py --dir D:/tes3conv --out docs/generated/Spell-Sources.md
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_common as gc  # noqa: E402

LOAD_ORDER = [
    "Morrowind.json", "Tribunal.json", "Bloodmoon.json", "Patch for Purists.json",
    "Tamriel_Data.json", "TR_Mainland.json", "TR_Factions.json", "Cyr_Main.json",
    "Sky_Main.json",
]
SPELL_TYPES = {"Spell", "Power"}
# Record types that can carry a script and that a player can meet.
SCRIPTED_TYPES = {"Book", "Activator", "Npc", "Creature", "Container", "Door", "MiscItem",
                  "Weapon", "Armor", "Clothing", "Ingredient", "Alchemy", "Light"}
ADDSPELL = re.compile(r'(\w+)\s*->\s*AddSpell[\s,]+"?([^"\r\n,;]+?)"?\s*(?:[\r\n;]|$)', re.I)
MOD_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R3_SPELLS = os.path.join(MOD_DIR, "scripts", "R3CommonLua", "spells.lua")


def player_addspells(text: str) -> list[str]:
    out = []
    for target, sid in ADDSPELL.findall(text or ""):
        if target.lower() == "player":
            out.append(sid.strip().lower())
    return out


def load(master_dir: str):
    spells, npcs, scripts, objects, infos = {}, {}, {}, {}, {}
    source, creatures = {}, {}
    for fname in LOAD_ORDER:
        path = os.path.join(master_dir, fname)
        if not os.path.exists(path):
            print(f"missing {path}", file=sys.stderr)
            continue
        print(f"reading {fname}", file=sys.stderr)
        topic = ""
        for o in gc.read_records(path):
            if not isinstance(o, dict):
                continue
            t = o.get("type")
            if t == "Dialogue":
                topic = o.get("id", "")
            elif t == "Spell":
                spells[o["id"].lower()] = o
                source[o["id"].lower()] = fname
            elif t == "Npc":
                npcs[o["id"].lower()] = o
                if o.get("script"):
                    objects[("Npc", o["id"].lower())] = o
            elif t == "Script":
                scripts[o["id"].lower()] = o
            elif t == "Creature":
                creatures[o["id"].lower()] = o
                if o.get("script"):
                    objects[("Creature", o["id"].lower())] = o
            elif t == "DialogueInfo":
                if "addspell" in (o.get("script_text") or "").lower():
                    infos[o["id"]] = (topic, o)
                else:
                    infos.pop(o["id"], None)
            elif t in SCRIPTED_TYPES and o.get("script"):
                objects[(t, o["id"].lower())] = o
    return spells, npcs, scripts, objects, infos, source, creatures


def collect(master_dir: str):
    """Return (spells, got, source, cast).

    spells: lowercase id -> spell record (last definition wins)
    got:    lowercase id -> {kind: set(where)}, kind in buyable/book/dialogue/script
    source: lowercase id -> file that last defines the spell
    cast:   lowercase id -> set(creature names) for spells in `got` that creatures
            also know (a change to the spell record changes them too)
    """
    spells, npcs, scripts, objects, infos, source, creatures = load(master_dir)

    def ok(sid):
        s = spells.get(sid)
        return s is not None and s["data"].get("spell_type") in SPELL_TYPES

    got = defaultdict(lambda: defaultdict(set))   # spell -> kind -> set(where)
    for nid, npc in npcs.items():
        if "OFFERS_SPELLS" not in ((npc.get("ai_data") or {}).get("services") or ""):
            continue
        for sid in npc.get("spells", []):
            if ok(sid.lower()):
                got[sid.lower()]["buyable"].add(npc.get("name") or npc["id"])

    users = defaultdict(list)                      # script id -> [(type, id, name)]
    for (t, oid), o in objects.items():
        users[o["script"].lower()].append((t, o["id"], o.get("name", "")))
    for scid, sc in scripts.items():
        if "test" in scid:          # developer test scripts (T_ScTest_*, testPlayerStats)
            continue
        for sid in player_addspells(sc.get("text", "")):
            if not ok(sid):
                continue
            us = users.get(scid, [])
            books = [u for u in us if u[0] == "Book"]
            if books:
                for _, bid, bname in books:
                    got[sid]["book"].add(f"{bname or bid} ({bid})")
            else:
                where = ", ".join(f"{u[0]} {u[2] or u[1]}" for u in us) or "global/quest"
                got[sid]["script"].add(f"{sc['id']}: {where}")
    for iid, (topic, info) in infos.items():
        for sid in player_addspells(info.get("script_text", "")):
            if ok(sid):
                who = info.get("speaker_id") or info.get("speaker_faction") or "any"
                got[sid]["dialogue"].add(f"{topic} ({who})")
    cast = defaultdict(set)
    for cid, cr in creatures.items():
        for sid in cr.get("spells", []):
            if sid.lower() in got:
                cast[sid.lower()].add(cr.get("name") or cr["id"])
    return spells, got, source, cast


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=gc.DEFAULT_MASTER_DIR, help="tes3conv JSON folder")
    ap.add_argument("--out", default=os.path.join(MOD_DIR, "docs", "generated", "Spell-Sources.md"))
    args = ap.parse_args()

    spells, got, source, cast = collect(args.dir)
    r3 = set(re.findall(r'^    "(.+)",$', open(R3_SPELLS, encoding="utf-8").read(), re.M))

    def name(sid):
        return spells[sid].get("name") or spells[sid]["id"]

    def row(sid, where):
        s = spells[sid]
        flag = "R3" if sid in r3 else ""
        return (f"| {s['id']:<34} | {name(sid):<34} | {s['data'].get('spell_type'):<5} "
                f"| {source[sid].replace('.json', ''):<17} | {flag:<2} | {where} |")

    head = ("| Spell id                           | Name                               | Type  "
            "| Defined in        | R3 | Where |\n"
            "|------------------------------------|------------------------------------|-------"
            "|-------------------|----|-------|")
    lines = ["# Spell Sources", "",
             "How the player can get each spell in the Tamriel Rebuilt load order",
             "(vanilla, Tamriel Data, Tamriel Rebuilt, Project Cyrodiil, Skyrim: Home of",
             "the Nords). Generated by `tools/spells/find_spell_sources.py` from the tes3conv",
             "JSON. R3 = in the player spell list (Spells Compensation)",
             "(`scripts/R3CommonLua/spells.lua`).", "",
             "Script and dialogue sources come from `Player->AddSpell` in mwscript.",
             "Spells added by Lua scripts (`.lua` files of Tamriel Data or Tamriel",
             "Rebuilt) are not in these records and are not listed.", ""]
    sections = [
        ("Buyable", "buyable", "merchants"),
        ("Books", "book", "book"),
        ("Dialogue", "dialogue", "topic (speaker)"),
        ("Other Scripts", "script", "script: objects"),
    ]
    for title, kind, label in sections:
        ids = sorted((s for s in got if kind in got[s]), key=lambda s: name(s).lower())
        lines += ["-" * 60, "", f"## {title} ({len(ids)})", "", f"Where: {label}.", "", head]
        for sid in ids:
            w = sorted(got[sid][kind])
            where = f"{len(w)} merchants" if kind == "buyable" else "; ".join(w)
            lines.append(row(sid, where.replace("|", "/")))
        lines.append("")

    ids = sorted(cast, key=lambda s: name(s).lower())
    lines += ["-" * 60, "", f"## Creatures ({len(ids)})", "",
              "Spells from the lists above that creatures also know. The record is",
              "shared, so R3 changes to the spell (base costs, duration) also",
              "change these creatures' spells and the magicka they need.", "",
              "Where: creatures (by name).", "", head]
    for sid in ids:
        lines.append(row(sid, ", ".join(sorted(cast[sid])).replace("|", "/")))
    lines.append("")

    not_buyable = sorted((s for s in got if "buyable" not in got[s]), key=lambda s: name(s).lower())
    lines += ["-" * 60, "", f"## Not Buyable ({len(not_buyable)})", "",
              "Spells the player can only get from books, dialogue or scripts.", "", head]
    for sid in not_buyable:
        lines.append(row(sid, ", ".join(sorted(got[sid])).replace("|", "/")))
    lines.append("")

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="") as f:
        f.write("\r\n".join(lines))
    counts = {k: sum(1 for s in got if k in got[s]) for _, k, _ in sections}
    print(f"wrote {args.out}: {counts}, creatures {len(cast)}, not buyable {len(not_buyable)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
