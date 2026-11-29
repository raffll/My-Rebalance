# README Review

Changes to go through one by one. Mark each `[x]` when applied or `[-]` when
rejected.

------------------------------------------------------------

## Code

### 1. [x] Slowfall rename cannot be turned off

`sEffectSlowFall` (SlowFall -> Slowfall) is its own group in
`scripts/R3CoreLua/data.lua` (`key = "slowfall"`) with no menu setting, so it is
always applied, also with the Vanilla preset.

Proposed: move it into the Magic > Spell Names group (`spellNames`).

------------------------------------------------------------

## README.md

### 2. [x] Intro paragraph: enchanted items

Current:
```
spells keep their stored cost and full enchanted items become partly empty.
```

Proposed:
```
spells keep their stored cost and full enchanted items keep their old charge.
```

### 3. [x] Intro bullet: duplicate of the opening line

Current:
```
- Allows any combination of plugins (none needs another to load)
```

Proposed: remove (the opening line says "Every plugin is independent").

### 4. [x] Plugin table: Spells Compensation row

Current:
```
Adjusts player spell durations and costs to the spell costs
```

Proposed:
```
Adjusts player spell durations and costs to the base costs
```

### 5. [x] Movement bullet

Current:
```
- Raises walk, run and swim speed by 25% for everyone
```

Proposed:
```
- Raises walk, run and swim speed by 25% or 50% for everyone
```

### 6. [x] Barter bullet

Current:
```
- Raises the time it takes for a merchant's gold to reset from 1 day to 30 days
```

Proposed:
```
- Makes merchant gold reset every 30 days instead of every day
```

### 7. [x] Factions bullet

Current:
```
- Covers the ten joinable vanilla factions and the East Empire Company (its
  last rank, 9, needs 55)
```

Proposed:
```
- Covers the ten joinable vanilla factions and the East Empire Company (rank 9
  needs 55)
```

### 8. [x] Traps bullets

Current:
```
- Makes traps more difficult to disarm depending on the spell cost of the trap
- Raises the cost of common trap spells
- Recalculates trap spell costs from the vanilla spell cost formula, with
  vanilla base costs (the stored vanilla costs were far below it)
```

Proposed:
```
- Makes traps more difficult to disarm, more so for stronger traps
- Raises the spell cost of common traps to match their strength (vanilla
  costs were far too low)
```

### 9. [x] Elemental shields bullet

Current:
```
- Raises the damage ratio of elemental shields from 1/10 magnitude to 1/1
```

Proposed:
```
- Makes elemental shields hit attackers 10x harder
```

### 10. [x] Slowfall bullet (after item 1)

Proposed, added to the Magic bullets:
```
- Renames the SlowFall effect to Slowfall
```

### 11. [x] Core - Crime intro

Current:
```
Use together with Crime > Harsher Crime, and disable both
together.
```

Proposed:
```
Use it with Crime > Harsher Crime and disable both at once.
```

### 12. [x] Merchant Creatures label

Current: `*Merchants Gold*`

Proposed: `*Merchant Gold*`

### 13. [x] Potions Tiering bullets

Current:
```
- Uses the column of base cost / 40 for effects without magnitude (Paralyze,
  Silence, Invisibility, Water Breathing, ...), duration only
- Uses magnitude from column 1 for Damage effects and keeps their duration
```

Proposed:
```
- Sets only the duration of effects without magnitude (Paralyze, Silence,
  Invisibility, Water Breathing, ...)
- Sets only the magnitude of Damage effects
```

### 14. [x] Spells Compensation opening

Current:
```
Fixes non-autocalc player spells keeping their stored cost when spell effect
base costs change (the engine reprices only autocalc spells). Converts player
spells (bought, or added by a book, dialogue or script) to the base costs the
game has at startup, so they keep their value.
Works with any spell effect rebalance mod. With vanilla base costs nothing
changes.
```

Proposed:
```
Keeps player spells (bought, or added by a book, dialogue or script) worth
their cost when spell effect base costs change. The engine reprices only
autocalc spells, so this plugin reprices the others and adjusts durations.
Works with any spell effect rebalance mod. With vanilla base costs nothing
changes.
```

### 15. [x] Spells Compensation bullets

Current:
```
- Multiplies the duration by the base cost change when it is a whole factor and
  the result is a whole number of seconds (Feather 1 -> 0.1: 10s -> 100s)
- Keeps the duration when it is not (Fire Damage 5 -> 8, 3s x 1/2 = 1.5s)
- Rescales the stored cost of non-autocalc spells by the engine cost formula
- Does NOT change autocalc spells beyond the duration (the engine prices them)
- Covers 688 spells of vanilla, Tamriel Data and Tamriel Rebuilt
```

Proposed:
```
- Lengthens or shortens spell durations when the effect gets cheaper or more
  expensive by a whole factor (Feather 10s -> 100s)
- Keeps the duration when it would not stay a whole number of seconds, or
  when the change is not a whole factor (Fire Damage)
- Reprices non-autocalc spells
- Does NOT change magnitude, area or range
- Does NOT change autocalc spells beyond the duration (the engine prices them)
- Covers 688 spells of vanilla, Tamriel Data and Tamriel Rebuilt
```

Reason: the current example is wrong (Fire Damage is x 0.625, not x 1/2, and
its duration is never changed) and "multiplies by the base cost change" is the
inverse of what happens.

### 16. [x] Enchantments Refill bullets

Current:
```
- Refills items whose stored charge equals the old maximum of their enchantment
- Does NOT touch items with less charge: used ones, or ones the content files
  place with less charge
- Checks each item once per change, as it is met: player inventory at load,
  NPC, creature and container inventories and world items when they become
  active
- Compares with the maximum the save was played with, or for a new game and a
  save made without this plugin, the maximum at vanilla base costs
- Covers Cast When Used and Cast When Strikes enchantments
```

Proposed:
```
- Refills items that were full before the change
- Does NOT touch items with less charge: used ones, or ones the content
  files place with less charge
- Checks the player inventory at load, and NPC, creature and container
  inventories and world items when they become active
- Takes "full" from the save, or from vanilla for a new game or a save made
  without this plugin
- Covers Cast When Used and Cast When Strikes enchantments
```

------------------------------------------------------------

## README - Races & Birthsigns.md

### 17. [x] Block labels

- *Current* -> *R3*
- Add `*Skill Bonuses*` above the skill blocks
- Add `*Unchanged*` above the Dunmer and The Warrior ability blocks

### 18. [x] Khajiit effect name

Current: `SlowFall` in Feline Grace

Proposed: `Slowfall`
