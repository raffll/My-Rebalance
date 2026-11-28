# Remastered Rebalance Redux - TODO

Work that is not in the mod yet. Each item has a folder here with its old
README (values) and, where it exists, its code.

| Item                                | Folder                                 | Status                    |
|-------------------------------------|----------------------------------------|---------------------------|
| R3 - Enchantments                   | `R3 - Enchantments/`                   | portable now              |
| R3 - Creatures                      | `R3 - Creatures/`                      | blocked: no creature API  |
| R3 - Races & Birthsigns             | `R3 - Races & Birthsigns/`             | races only: no birthsigns |
| R3 - Optional - Morag Tong Polished | `R3 - Optional - Morag Tong Polished/` | blocked: mwscript         |
| R3 - Spells & Enchantments Rounding | `R3 - Spells & Enchantments Rounding/` | code kept, not shipped    |
| Hand changes from main              | `Hand Changes from main/`              | list only                 |

The removed ESP plugins are in git history on branch `3.0`: Enchantments,
Creatures, Races & Birthsigns up to `3ad4af2`, Morag Tong Polished up to
`2a19792`. Port them as Lua plugins where the API allows it, following the mod
rules in steering.

Before starting, check each record type against the `openmw.content` API of the
target OpenMW build (`files/lua_api/openmw/content.lua`). The version read when
this was written (master) lists: activators, apparatuses, attributes, books,
classes, doors, enchantments, factions, game settings, globals, ingredients,
levelled lists, lights, lockpicks, magic effects, miscs, potions, probes, races,
repairs, skills, spells, statics, sounds, weathers. It has no creatures, NPCs or
birthsigns.

------------------------------------------------------------

## R3 - Enchantments

19 enchanting records (vanilla and Tamriel Data scrolls and item enchantments)
kept in line with the spell changes (new magnitudes and durations).
Reference: `docs/TODO/R3 - Enchantments/Old README.md`.

- API: `content.enchantments` exists, so this can be ported now.
- Depends on the spell effect base costs. The values assume the R3 base costs,
  so apply them only when Rebalanced Spell Costs is on, or better, compute
  them like R3 - Spells Compensation does: factor = vanilla base cost / base
  cost in the game (`scripts/R3CommonLua/vanilla.lua`), so Core off changes
  nothing.
- Decide: a fixed value table (as the ESP) or a rule (dynamic, covers other
  mods' enchantments like Spells Compensation does for player spells).
- Tamriel Data records only when Tamriel Data is loaded (skip missing ids).

------------------------------------------------------------

## R3 - Creatures

8 creatures with more magicka, so they can cast their spells at the new base
costs (for example the flame and frost atronachs and the Ascended Sleeper).
Reference: `docs/TODO/R3 - Creatures/Old README.md`.

- API: blocked. `openmw.content` has no creature records. Options: wait for the
  API, or add the values with a local script (not at load time), or keep a
  small ESP for this one.
- Only needed when R3 - Core's base costs are on. If it stays an ESP it cannot
  follow the setting; a Lua version can.

------------------------------------------------------------

## R3 - Races & Birthsigns

8 races and 10 birthsigns rebalanced, plus 29 new `raffll_*` ability spells.
Reference: `docs/TODO/R3 - Races & Birthsigns/Old README.md`.

- API: `content.races` and `content.spells` exist; birthsigns do not, so the
  birthsign half is blocked. Check whether race records expose their spell list
  and skill bonuses before starting.
- New spells are records that do not exist in vanilla: the record integrity
  rule in `mod-rules.md` ("never add records that do not exist in vanilla or
  Tamriel Data") needs an exception for them.
- Possible split: races now (Lua), birthsigns later.

------------------------------------------------------------

## R3 - Optional - Morag Tong Polished

Compatibility patch for the Morag Tong Polished mod: the `R3 - Core - Crime`
writ script (`BILL_MT_calc_legit_kills`, bounty removed per writ 1080 -> 6000)
plus the Neloth writ (`CS_WritNeloth`). Reference: `docs/TODO/R3 - Optional -
Morag Tong Polished/Old README.md`.

- API: blocked. Lua cannot change mwscript, so it stays an ESP.
- It replaces the same script as `R3 - Core - Crime.esp`; it must load after it,
  or become an alternative version of `R3 - Core - Crime` for Morag Tong
  Polished users.
- The old ESP and JSON were in `optional/` (git history).

------------------------------------------------------------

## R3 - Spells & Enchantments Rounding

Rounded the magnitude ranges of player spells and of every enchantment so each
range end is 1 or a multiple of 5. Kept in `docs/TODO/R3 - Spells &
Enchantments Rounding/`: `Rules.md`, `load.lua` and the `.omwscripts` file. To
restore, move `load.lua` to `scripts/R3RoundingLua/` and the `.omwscripts` file
to the repo root. Result doc: `python tools/gen_rounding_doc.py
--dir <tes3conv folder>` writes
`docs/generated/Spells-Enchantments-Rounding.md`.

- Changes 69 of the 688 player spells and 362 enchantments, mostly by one or
  two points: cosmetic.
- Fixed enchantments: cost and charge were scaled separately by the formula
  ratio, so tiny ratios gave off-by-one charges (T_Use_DollFrost cost 500,
  charge 2500 -> 2499). Fix if it returns: scale the charge by the actual cost
  change (new cost / old cost).
- Changing enchantment magnitudes breaks R3 - Enchantments Refill: it computes
  the old maximum from the current (rounded) magnitudes, which no longer match
  the stored charge. Fix: Rounding writes the original magnitudes it changed
  into a string game setting, Refill reads it with `core.getGMST`. Or round
  spells only.

------------------------------------------------------------

## Hand changes from main

`main` (commit `8af8af0`) had hand-edited spells and potions in ESPs. 3.0 uses
rules instead, so these are not carried over and most are not wanted. The full
list, with what 3.0 gives instead, is in
`docs/TODO/Hand Changes from main/Hand Changes.md`:

- Starting spells: main swapped four (Detect Creature, Exhausting Touch, Feet of
  Notorgo, Shield). Lua could do it (spell records have a starter flag).
- 99 spells where main's magnitude, duration or range differ from the 3.0 rule
  (counted against the old buyable list, before book, dialogue and script
  spells were added).
- 10 spells switched between autocalc and a fixed cost.
- 3 spell renames not in Core's Spell Names.
- 6 multi-effect potions tiered by hand (the tier rule skips them).

------------------------------------------------------------

## Tools and docs when a plugin returns

- Add its section to `README.md` (repo root), written by hand.
- Remove the matching `docs/TODO/` folder. The old README generators were
  removed (git history has them).
