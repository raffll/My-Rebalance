#!/usr/bin/env python3
"""Draft: R3 - Core README sections laid out by settings menu group.

Reads README.md, rebuilds the R3 - Core section so each `###` is a menu group
and each value block is labelled with the setting that controls it, and writes
the whole README as a draft (README.md itself is not touched):

- docs/generated/README-menu-draft.md
- docs/generated/README-menu-draft.bbcode
- docs/generated/README-menu-draft.html

Usage:
  py tools/readme/draft_menu_layout.py
"""
from __future__ import annotations
import os
import re
import sys

MOD_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bbcode_preview as bp  # noqa: E402
import readme_to_bbcode as rb  # noqa: E402

GEN = os.path.join(MOD_DIR, "docs", "generated")


def parse(core: str) -> dict:
    """{section: {"blocks": {label: code lines}, "bullets": [bullet text]}}"""
    sections, name, label = {}, None, None
    lines, i = core.split("\n"), 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("### "):
            name = line[4:].strip()
            sections[name] = {"blocks": {}, "bullets": []}
        elif name and re.fullmatch(r"\*[^*]+\*", line.strip()):
            label = line.strip().strip("*")
        elif name and line.strip() == "```":
            j = i + 1
            while lines[j].strip() != "```":
                j += 1
            sections[name]["blocks"][label] = lines[i + 1:j]
            i = j
        elif name and line.startswith("- "):
            sections[name]["bullets"].append(line)
        elif name and line.startswith("  ") and sections[name]["bullets"]:
            sections[name]["bullets"][-1] += "\n" + line
        i += 1
    return sections


def rows(block: list[str], *keys: str) -> list[str]:
    """Rows of a block whose name column starts with one of keys (header rows kept)."""
    keep = []
    for row in block:
        if row.startswith(" ") or any(row.startswith(k) for k in keys):
            keep.append(row)
    return keep


def without(block: list[str], *keys: str) -> list[str]:
    return [row for row in block if not any(row.startswith(k) for k in keys)]


def build(s: dict) -> str:
    out: list[str] = []

    def section(title: str) -> None:
        out.extend(["------------------------------------------------------------", ""])
        out.extend([f"### {title}", ""])

    def block(label: str, lines: list[str]) -> None:
        out.extend([f"*{label}*", "```", *lines, "```", ""])

    def bullets(*items: str) -> None:
        out.extend(items)
        out.append("")

    b = lambda sec: s[sec]["bullets"]  # noqa: E731
    k = lambda sec, lab: s[sec]["blocks"][lab]  # noqa: E731

    section("Character")
    health = b("Health")
    state = health[1:]
    state[0] = ("- Keeps maximum health at the formula above, so raising Endurance also\n"
                "  raises the health of every earlier level")
    skills = b("Skills")
    block("Health Gain", k("Health", "Game Settings"))
    bullets(health[0])
    block("State-Based Health", ["Maximum health                              (base Strength + base Endurance) / 2",
                                 "                                            + level-ups x base Endurance",
                                 "                                            x fLevelUpHealthEndMult"])
    bullets(*state)
    block("Skill Changes: Armorer", k("Skills", "Armorer"))
    bullets(*skills[:2])
    block("Skill Changes: Enchant", k("Skills", "Enchant"))
    bullets(*skills[2:])

    section("Movement")
    block("Movement Speed", k("Movement", "Game Settings"))
    bullets(*b("Movement"))

    section("Barter & Travel")
    block("Merchant Gold Reset", k("Barter", "Game Settings"))
    bullets(*b("Barter"))
    block("Pricier Guild Travel", k("Travel", "Game Settings"))
    bullets(*b("Travel"))

    section("Crime")
    block("Harsher Crime", k("Crime", "Game Settings"))
    bullets(*b("Crime"))

    section("Factions")
    block("Harder Faction Ranks", k("Factions", "Favoured Attribute Requirements"))
    bullets(*b("Factions"))

    section("Thievery")
    lock, traps = b("Lockpicking"), b("Traps")
    block("Easier Pickpocket", k("Pickpocket", "Game Settings"))
    bullets(*b("Pickpocket"))
    block("Harder Locks", k("Lockpicking", "Game Settings"))
    bullets(lock[0])
    block("Open Spell Changes", k("Lockpicking", "Spell Effects"))
    block("Open Spell Changes: Spell Magnitudes", k("Lockpicking", "Spell Magnitudes"))
    block("Open Spell Changes: Scroll Prices", k("Lockpicking", "Scroll Prices"))
    block("Open Spell Changes: Scroll Magnitudes", k("Lockpicking", "Scroll Magnitudes"))
    bullets(*lock[1:])
    block("Harder Traps", k("Traps", "Game Settings"))
    bullets(traps[0])
    block("Harder Traps: Common Trap Costs", k("Traps", "Common Trap Costs"))
    bullets(*traps[1:])

    section("Alchemy")
    alch = b("Alchemy")
    block("Weaker Potions", k("Alchemy", "Game Settings"))
    bullets(alch[0])
    block("Pricier Master Apparatus", k("Alchemy", "Apparatus Prices"))
    bullets(alch[1])
    block("Potion Names", k("Alchemy", "Potion Names"))
    bullets(*alch[2:])

    section("Enchanting")
    gm, ench = k("Enchant", "Game Settings"), b("Enchant")
    block("No Item Recharge", rows(gm, "fMagicItemRechargePerSecond"))
    bullets(ench[0])
    block("Easier Self-Enchanting", rows(gm, "fEnchantmentChanceMult"))
    bullets(ench[1])
    block('Hide "Not Enough Charge"', rows(gm, "sMagicInsufficientCharge"))
    bullets(*ench[2:])

    section("Magic")
    magic = b("Magic")
    for school in ("Alteration", "Destruction", "Illusion", "Mysticism", "Restoration"):
        lines = k("Magic", f"Spell Effect Base Costs: {school}")
        if school == "Alteration":
            lines = without(lines, "Open ")
        block(f"Rebalanced Spell Costs: {school}", lines)
    bullets(magic[0], "- Also sets Open to 12, the same as Open Spell Changes (see Thievery)")
    gm = k("Magic", "Game Settings")
    block("Stronger Elemental Shields", rows(gm, "fElementalShieldMult"))
    bullets(magic[1])
    names = k("Magic", "Spell Names")
    renamed = rows(names, "burden of sin", "great burden of sin", "lightning shield", "shock shield",
                   "frost_shield", "fire_fathasa_unique")
    misspelled = rows(names, "masterful transcendant wisdom", "rest of st. merris", "ulms juicedaw's feather")
    assert len(renamed) + len(misspelled) == len(names), "unsorted spell name"
    block("Spell Names", renamed + [""] + misspelled + [""] + rows(gm, "sEffectSlowFall"))
    bullets(*magic[2:])
    return "\n".join(out).rstrip("\n") + "\n"


def main() -> int:
    with open(os.path.join(MOD_DIR, "README.md"), encoding="utf-8-sig") as handle:
        md = handle.read().replace("\r\n", "\n")
    start = md.index("### Health")
    end = md.index("------------------------------------------------------------\n\n## R3 - Core - Crime")
    draft = md[:start] + build(parse(md[start:end])) + "\n" + md[end:]
    old = draft[draft.index("*Guard Greeting*"):draft.index("------------------------------------------------------------\n\n## R3 - Core - Merchant")]
    crime = parse("### Crime\n" + old)["Crime"]
    gb, mt = crime["bullets"]
    new = ("*Guard Greeting*\n```\n" + "\n".join(crime["blocks"]["Guard Greeting"]) + "\n```\n\n" + gb + "\n\n"
           "*Morag Tong Writs*\n```\n" + "\n".join(crime["blocks"]["Morag Tong Writs"]) + "\n```\n\n" + mt + "\n\n")
    draft = draft.replace(old, new)
    os.makedirs(GEN, exist_ok=True)
    with open(os.path.join(GEN, "README-menu-draft.md"), "w", encoding="utf-8", newline="\n") as handle:
        handle.write(draft)
    full = draft.rstrip("\n") + "\n" + rb.changelog_section(os.path.join(MOD_DIR, "CHANGELOG.md"))
    bbcode = rb.nexus_layout(rb.convert(full, True))
    with open(os.path.join(GEN, "README-menu-draft.bbcode"), "w", encoding="utf-8", newline="\n") as handle:
        handle.write(bbcode)
    with open(os.path.join(GEN, "README-menu-draft.html"), "w", encoding="utf-8") as handle:
        handle.write(f"<!doctype html><html><head><meta charset='utf-8'><style>{bp.STYLE}</style></head>"
                     f"<body>{bp.render(bbcode)}</body></html>\n")
    print(f"draft written to {GEN}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
