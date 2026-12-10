# Remastered Rebalance Redux

A modular rebalance of Morrowind for OpenMW. Every plugin is independent and
every feature can be turned off.

- **R3 - Core** (Lua) changes game settings, skills, spell costs, prices and
  names, each of which can be turned off in Options > Scripts > Remastered
  Rebalance Redux (with Vanilla and Rebalance presets)
- **R3 - Core - Crime** (ESP) changes the guard greeting and the Morag Tong
  writ script, which Lua cannot change
- **R3 - Core - Merchant Creatures** (ESP) lowers the gold of two merchant
  creatures, which Lua cannot change
- **R3 - Potions Tiering** (Lua) sets every graded potion (Bargain to
  Exclusive) to one magnitude and duration table, scaled by the effect base
  cost
- **R3 - Spells Compensation** (Lua) rescales the stored cost of non-autocalc
  spells or converts durations, so player spells keep their value after spell
  effect base costs change
- **R3 - Enchantments Refill** (Lua) keeps full enchanted items full when base
  costs change (previously they kept their old charge)
- **R3 - Enchanters Soul Gems** (Lua) stocks enchanters with empty soul gems
- **R3 - Starting Spells** (Lua) replaces three expensive starting spells with
  cheaper ones
- **R3 - Races & Birthsigns** (ESP) rebalances race skill bonuses, race
  abilities and birthsigns

All Lua plugins except **R3 - Core** read records and spell effect base costs
from the game, whether **R3 - Core** or another mod set them, so they work with
vanilla, other rebalance mods, Tamriel Data and Tamriel Rebuilt.

------------------------------------------------------------

## R3 - Core

Settings are in Options > Scripts > Remastered Rebalance Redux. Restart the
game to apply (Retroactive Endurance Health applies at once).

- Presets
  - `Preset` (Vanilla, Rebalance)
- Character
  - `Health Gain Per Level` (Vanilla, 75%, 50%), default 50%
  - `Retroactive Endurance Health`
  - `Armorer & Enchant Training Adjustments`
- Movement
  - `Movement Speed` (Vanilla, +25%, +50%), default +25%
- Barter & Travel
  - `Merchant Gold Reset` (Hour, Day, Month), default Month
  - `Pricier Mages Guild Travel`
- Crime
  - `Bigger Bounties`
- Factions
  - `Harder Faction Ranks`
- Thievery
  - `Easier Pickpocket`
  - `Harder Locks`
  - `Rebalanced Open Magic`
  - `Harder Traps`
- Alchemy
  - `Weaker Potions`
  - `Pricier Secret Master's Apparatus`
  - `Consistent Potion Names`
- Enchanting
  - `No Item Recharge`
  - `Easier Self-Enchanting`
  - `Hide "Not Enough Charge"`
- Magic
  - `Rebalanced Effect Costs`
  - `Stronger Elemental Shields`
  - `Fixed Spell Names`

All settings are on by default. Preset sets every setting at once: Rebalance
to the defaults, Vanilla to off or the vanilla choice.

### Health

*Game Settings*
```
                                            Vanilla     75%         50%
fLevelUpHealthEndMult                       0.1         0.075       0.05
```

- Lowers the health gained at level-up from 10% of Endurance to 7.5% or 5%
- Retroactive Endurance Health: keeps maximum health equal to (base Strength +
  base Endurance) / 2 + level-ups x base Endurance x fLevelUpHealthEndMult, so
  raising Endurance also raises the health of every earlier level
- Updates at once when base Strength, base Endurance or the level changes,
  and keeps the damage taken
- Does NOT count Fortify, Drain or Damage Attribute effects (Fortify Health
  still adds on top)
- Applies to the player only

### Skills

*Armorer*
```
Governing Attribute                         Strength -> Endurance
Successful Repair                           0.4 -> 1.0
```

*Enchant*
```
Recharge                                    5.0 -> 2.0
```

- Makes Armorer count toward Endurance at level-up (instead of Strength)
- Raises Armorer experience per successful repair by 2.5x
- Lowers Enchant experience per recharge by 2.5x

### Movement

*Game Settings*
```
                                            Vanilla     +25%        +50%
fMinWalkSpeed                               100         125         150
fMaxWalkSpeed                               200         250         300
fMinWalkSpeedCreature                       5           6.25        7.5
fMaxWalkSpeedCreature                       300         375         450
```

- Raises walk, run and swim speed by 25% or 50% for everyone
- Does NOT change levitation speed

### Barter

*Game Settings*
```
                                            Hour        Day         Month
fBarterGoldResetDelay                       1           24          720
```

- Makes merchant gold reset every hour, every day (vanilla) or every 30 days
  (default)

### Travel

*Game Settings*
```
fMagesGuildTravel                           10 -> 50
```

- Raises the price of guild guide travel by 5x

### Crime

*Game Settings*
```
iCrimeKilling                               1000 -> 5000
iCrimeAttack                                40 -> 1000
iCrimePickPocket                            25 -> 250
iCrimeTresspass                             5 -> 500

iDaysinPrisonMod                            100 -> 500
```

- Raises bounties: murder 5x, assault 25x, pickpocketing 10x, trespassing 100x
- Does NOT change theft bounties
- Keeps prison time the same for every crime except assault (from 1 day to 2)
  and theft
- Reduces prison time for theft from 1 day per 100 gold to 1 day per 500 gold

### Factions

*Favoured Attribute Requirements*
```
Rank 6 attributes                           31 -> 35
Rank 7 attributes                           32 -> 40
Rank 8 attributes                           33 -> 45
Rank 9 attributes                           34 -> 50
Rank 10 attributes                          35 -> 55
```

- Raises the favoured attribute requirements of the top five ranks
- Does NOT change skill or reputation requirements
- Covers the ten joinable vanilla factions and the East Empire Company (rank 9
  needs 55)

### Pickpocket

*Game Settings*
```
iPickMaxChance                              75 -> 100
fPickPocketMod                              0.3 -> 0.001
```

- Raises the pickpocket chance cap from 75% to 100%
- Lowers the item value penalty from 3 to 0.01 points per gold

### Lockpicking

*Game Settings*
```
fPickLockMult                               -1 -> -1.25
```

*Spell Effects*
```
Open                                        6 -> 12
```

*Spell Magnitudes*
```
ondusi's open door                          50 -> 40                            Ondusi's Open Door
strong open                                 50 -> 60                            Strong Open
great open                                  50 -> 80                            Great Open
```

*Scroll Prices*
```
sc_ondusisunhinging                         73 -> 173                           Scroll of Ondusi's Unhinging
```

*Scroll Magnitudes*
```
sc_ekashslocksplitter_en                    100 -> 80-100                       Scroll of Ekash's Lock Splitter
```

- Makes locks 25% more difficult to pick
- Nerfs Open spells, scrolls and enchantments: each point of Open costs twice
  the magicka, so opening the same lock needs about twice as much

### Traps

*Game Settings*
```
fTrapCostMult                               0 -> -0.75
```

*Common Trap Costs*
```
trap_fire00                                 3 -> 8                              Fire Trap
trap_frost00                                3 -> 8                              Frost Trap
trap_shock00                                5 -> 12                             Shock Trap
trap_health00                               8 -> 13                             Lifeforce Trap
trap_poison00                               16 -> 81                            Poison Trap
trap_paralyze00                             13 -> 21                            Paralysis Trap
trap_silence00                              37 -> 61                            Silence Trap
trap_fire_killer                            3 -> 63                             Master Fire Trap
trap_frost_killer                           3 -> 63                             Master Frost Trap
trap_shock_killer                           5 -> 88                             Master Shock Trap
trap_poison_killer                          16 -> 169                           Master Poison Trap
```

- Makes traps more difficult to disarm, more so for stronger traps
- Raises the spell cost of common traps to match their strength (vanilla
  costs were far too low)

### Alchemy

*Game Settings*
```
fPotionStrengthMult                         0.5 -> 0.25
```

*Apparatus Prices*
```
apparatus_sm_mortar_01                      6000 -> 30000                       Secret Master's Mortar & Pestle
apparatus_sm_alembic_01                     1600 -> 8000                        Secret Master's Alembic
apparatus_sm_calcinator_01                  3200 -> 16000                       Secret Master's Calcinator
apparatus_sm_retort_01                      1000 -> 5000                        Secret Master's Retort
```

*Potion Names*
```
Bargain Damage Agility Potion               Bargain Damage Agility
Bargain Damage Fatigue Potion               Bargain Damage Fatigue
Bargain Damage Health Potion                Bargain Damage Health
Bargain Damage Magicka Potion               Bargain Damage Magicka
Bargain Potion of Fire Shield               Bargain Fire Shield
Bargain Fortify Health Potion               Bargain Fortify Health
Bargain Potion of Fortify Luck              Bargain Fortify Luck
Bargain Potion of Fortify Speed             Bargain Fortify Speed
Bargain Potion of Frost Shield              Bargain Frost Shield
Bargain Potion of Invisibility              Bargain Invisibility
Cheap Potion of Fire Shield                 Cheap Fire Shield
Cheap Potion of Fortify Health              Cheap Fortify Health
Cheap Potion of Fortify Luck                Cheap Fortify Luck
Cheap Potion of Fortify Magicka             Cheap Fortify Magicka
Cheap Potion of Fortify Speed               Cheap Fortify Speed
Cheap Potion of Frost Shield                Cheap Frost Shield
Cheap Potion of Invisibility                Cheap Invisibility
Cheap Potion of Levitation                  Cheap Rising Force Potion
Exclusive Potion of Fire Shield             Exclusive Fire Shield
Potion of Detect Enchantments               Potion of Detect Enchantment
Potion of Slowfalling                       Potion of Slowfall
Quality Potion of Fire Shield               Quality Fire Shield
Quality Potion of Invisibility              Quality Invisibility
Spoiled SlowFall Potion                     Spoiled Slowfall Potion
Standard Potion of Fire Shield              Standard Fire Shield
Standard Fortify Fatigue Potion             Standard Fortify Fatigue
Standard Fortify Health Potion              Standard Fortify Health
Standard Fortify Magicka Potion             Standard Fortify Magicka
Standard Resist Frost Potion                Standard Frost Resistance
Standard Potion of Frost Shield             Standard Frost Shield
Standard Potion of Invisibility             Standard Invisibility
Standard Restore Health Potion              Standard Restore Health
Standard Potion of Restore Luck             Standard Restore Luck
Standard Restore Magicka Potion             Standard Restore Magicka
```

- Halves the magnitude, duration and value of self-made potions
- Raises the price of Secret Master's apparatus by 5x
- Renames graded potions to `Grade Effect` (Bargain Fire Shield instead of
  Bargain Potion of Fire Shield) and fixes misspelled potion names

### Enchant

*Game Settings*
```
fMagicItemRechargePerSecond                 0.05 -> 0
fEnchantmentChanceMult                      3 -> 0.6
sMagicInsufficientCharge                    "Item does not have enough charge." -> ""
```

- Stops magic items from recharging naturally over time (you will need to use
  soul gems)
- Lowers the self-enchant chance penalty per enchant point from 3 to 0.6
- Hides the "not enough charge" message

### Magic

*Game Settings*
```
fElementalShieldMult                        0.1 -> 1
sEffectSlowFall                             SlowFall -> Slowfall
```

*Spell Effect Base Costs: Alteration*
```
Burden                                      1 -> 0.1
Feather                                     1 -> 0.1
Lock                                        2 -> 24
Open                                        6 -> 12
Shield                                      2 -> 1
Swift Swim                                  2 -> 0.5
```

*Spell Effect Base Costs: Destruction*
```
Damage Attribute                            8 -> 24
Damage Fatigue                              4 -> 2
Damage Magicka                              8 -> 4
Disintegrate Armor                          6 -> 0.6
Disintegrate Weapon                         6 -> 1.2
Drain Fatigue                               2 -> 0.2
Drain Magicka                               4 -> 0.4
Fire Damage                                 5 -> 8
Frost Damage                                5 -> 8
Poison                                      9 -> 8
Shock Damage                                7 -> 8
```

*Spell Effect Base Costs: Illusion*
```
Charm                                       5 -> 2.5
Paralyze                                    40 -> 80
Sound                                       3 -> 1
```

*Spell Effect Base Costs: Mysticism*
```
Absorb Fatigue                              4 -> 6
Absorb Health                               8 -> 16
Detect Animal                               0.75 -> 0.15
Detect Enchantment                          1 -> 0.2
Detect Key                                  1 -> 0.2
Reflect                                     10 -> 2.5
Spell Absorption                            10 -> 2.5
```

*Spell Effect Base Costs: Restoration*
```
Fortify Fatigue                             0.5 -> 0.25
Fortify Skill                               1 -> 4
Resist Blight Disease                       5 -> 0.25
Resist Common Disease                       2 -> 0.1
Resist Fire                                 2 -> 0.5
Resist Frost                                2 -> 0.5
Resist Magicka                              2 -> 0.5
Resist Poison                               2 -> 0.5
Resist Shock                                2 -> 0.5
Restore Attribute                           1 -> 8
Restore Fatigue                             1 -> 2.5
```

*Spell Names*
```
burden of sin                               Burden of Sin -> Great Burden of Sin
fire_fathasa_unique                         Fire Barrier -> Fathasa's Fire Barrier
frost_shield                                Frost Shield -> Weak Frost Shield
great burden of sin                         Great Burden of Sin -> Burden of Sin
lightning shield                            Lightning Shield -> Shock Shield
masterful transcendant wisdom               Masterful Transcendant Wisdom -> Masterful Transcendent Wisdom
rest of st. merris                          Rest of St. Merris -> Rest of St. Meris
shock shield                                Shock Shield -> Lightning Shield
ulms juicedaw's feather                     Ulms's Juicedaw's Feather -> Ulms' Juicedaw Feather
```

- Changes the magicka cost of every spell, scroll and enchantment that uses
  these effects
- Makes elemental shields hit attackers 10x harder
- Renames six spells so their names are consistent and unique
- Fixes three misspelled spell names
- Renames the SlowFall effect to Slowfall

------------------------------------------------------------

## R3 - Core - Crime

Complementary plugin for **R3 - Core**: dialogue and mwscript changes that Lua
cannot make. Enable or disable it together with Crime > Bigger Bounties.

*Guard Greeting*
```
58028831233554797                           5000 -> 20000
```

*Morag Tong Writs*
```
BILL_MT_calc_legit_kills                    -1080 -> -6000
```

- Makes guards attack on sight from a bounty of 20000 instead of 5000
- Raises the bounty removed per Morag Tong writ from 1080 to 6000 (one murder
  and one assault)

------------------------------------------------------------

## R3 - Core - Merchant Creatures

Complementary plugin for **R3 - Core**: creature records, which Lua cannot
change.

*Merchant Gold*
```
scamp_creeper                               5000 -> 500                         Creeper
mudcrab_unique                              10000 -> 1000                       Mudcrab
```

- Lowers the gold of the two richest merchants to 10%

------------------------------------------------------------

## R3 - Potions Tiering

Sets graded potions (Bargain to Exclusive) to a magnitude and duration tier
table. The tier comes from the effect base cost in the game.

*Tiers*
| Base cost |    10 |     5 |      2 |      1 |     0.5 |     0.2 |      0.1 |
|-----------|------:|------:|-------:|-------:|--------:|--------:|---------:|
| Bargain   |  1/3s |  2/6s |   3/9s |  6/18s |  10/30s |  20/60s |  60/180s |
| Cheap     |  2/6s |  3/9s |  4/12s |  8/24s |  15/45s |  30/90s |  80/240s |
| Standard  |  3/9s | 4/12s |  6/18s | 10/30s |  20/60s | 40/120s | 100/300s |
| Quality   | 4/12s | 6/18s |  8/24s | 15/45s |  30/90s | 60/180s | 150/450s |
| Exclusive | 6/18s | 8/24s | 10/30s | 20/60s | 40/120s | 80/240s | 200/600s |

*Base Cost Ranges*
```
Tier 10                                     base cost 7.07 and above
Tier 5                                      base cost 3.16 - 7.07
Tier 2                                      base cost 1.41 - 3.16
Tier 1                                      base cost 0.71 - 1.41
Tier 0.5                                    base cost 0.32 - 0.71
Tier 0.2                                    base cost 0.14 - 0.32
Tier 0.1                                    base cost below 0.14
```

- Sets every graded single-effect potion (id ending in _b, _c, _s, _q, _e) to
  the magnitude and duration of its grade and tier
- Picks the tier nearest to the effect base cost
- Sets only the duration of effects without magnitude (Paralyze, Silence,
  Invisibility, Water Breathing, ...), with the tier picked from their base cost
  divided by 40
- Sets only the magnitude of Damage effects
- Does NOT tier Fire, Frost and Shock Damage, Poison, effects without duration,
  multi-effect potions or potions with a magnitude range
- Does NOT change potion value

------------------------------------------------------------

## R3 - Spells Compensation

Converts player spells (bought, or added by a book, dialogue or script) to new
spell effect base costs. The engine recalculates the spell cost of autocalc
spells only.

Works with any spell effect rebalance mod. With vanilla base costs nothing
changes.

- Scales the spell duration to keep the spell cost (Feather 10s -> 100s), or
  recalculates the spell cost from the new base costs
- Does NOT change magnitude, area or range
- Covers the player spells of vanilla, Tamriel Data and Tamriel Rebuilt

------------------------------------------------------------

## R3 - Enchantments Refill

Keeps full enchanted items full when spell effect base costs change their
maximum charge.

- Refills items that were full before the change
- Does NOT touch items with less charge
- Covers Cast When Used and Cast When Strikes enchantments

------------------------------------------------------------

## R3 - Enchanters Soul Gems

Stocks enchanters with random empty soul gems.

*Soul Gem Stock*
```
misc_soulgem_petty                          0-5                                 Petty Soul Gem
misc_soulgem_lesser                         0-3                                 Lesser Soul Gem
misc_soulgem_common                         0-2                                 Common Soul Gem
misc_soulgem_greater                        0-1                                 Greater Soul Gem
misc_soulgem_grand                          0-1                                 Grand Soul Gem
```

- Gives every enchanter NPC that barters misc items a random stock of empty
  soul gems (at least one)
- Restocks only when all empty soul gems are sold, checked once per game day
- Counts every empty soul gem the enchanter has, also ones the player sold
- Does NOT stock enchanters without misc barter, who cannot sell soul gems

------------------------------------------------------------

## R3 - Starting Spells

*Starting Spells*
```
exhausting touch -> ironhand                75 -> 6                             Exhausting Touch -> Ironhand
feet of notorgo -> skylamp's shadow         45 -> 19                            Feet of Notorgo -> Skylamp's Shadow
tap energy -> absorb health [ranged]        180 -> 8                            Tap Energy -> Absorb Health [Ranged]
```

- Replaces three expensive starting spells with spells of the same role that
  cost 5 to 30 magicka (costs above at vanilla base costs)
- Does NOT change any spell values, only which spells can be picked as
  starting spells
- Applies to new games only (starting spells are picked at character creation)

------------------------------------------------------------

## R3 - Races & Birthsigns

Changes races and birthsigns. Values are in `README - Races & Birthsigns.md`.

*Races*

- Renames High Elf, Wood Elf, Dark Elf and Orc to Altmer, Bosmer, Dunmer and
  Orsimer
- Altmer: lowers Weakness to Fire from 50% to 25%
- Argonian: moves the 15 skill bonus from Athletics to Spear, adds 25% Resist
  Normal Weapons, 50 Swift Swim and a small magicka bonus, and makes Water
  Breathing permanent
- Bosmer: raises Beast Tongue from 5 to 15 and lowers female height
- Imperial: makes Star of the West a constant Restore Fatigue, and Voice of the
  Emperor charms and calms everyone around for 60s
- Khajiit: moves the 15 skill bonus from Acrobatics to Hand To Hand, adds 25%
  Resist Frost, Fortify Luck, Jump and Slowfall, makes Night Eye a constant 25
  (was 50 for 30s) and doubles Eye of Fear to 60s
- Nord: lowers Resist Frost from 100% to 75% and Resist Shock from 50% to 25%,
  replaces Woad and Thunder Fist with Blizzard Barrier (Frost and Lightning
  Shield)
- Orsimer: makes Berserk drop Fortify Health and halve Fortify Attack, with a
  harsher Agility drain

*Birthsigns*

- The Atronach: lowers Spell Absorption from 50% to 25%
- The Lord: lowers Weakness to Fire from 100% to 25%, makes Blood of the North a
  slow power (1 health per second for 10 minutes)
- The Mage: doubles the magicka bonus from 0.5x to 1x Intelligence
- The Ritual: merges Blessed Word and Blessed Touch into one area power, and
  Mara's Gift also restores magicka and fatigue
- The Serpent: makes Star-Curse a power lasting 300s instead of a 30s spell
- The Shadow: replaces Moonshadow's 60s Invisibility with a constant 20%
  Chameleon
- The Steed: adds 100 Feather to Charioteer
- The Thief: replaces Sanctuary 10 with Fortify Luck 25
- The Tower: makes Beggar's Nose a constant ability, and Tower Key gives
  Fortify Security 25 for 60s instead of Open 50

------------------------------------------------------------

## Load Order

*Plugins*
```
R3 - Core.omwscripts
R3 - Core - Crime.esp
R3 - Core - Merchant Creatures.esp
R3 - Potions Tiering.omwscripts
R3 - Spells Compensation.omwscripts
R3 - Enchantments Refill.omwscripts
R3 - Enchanters Soul Gems.omwscripts
R3 - Starting Spells.omwscripts
R3 - Races & Birthsigns.esp
```

- Load **R3 - Potions Tiering** and **R3 - Spells Compensation** after
  **R3 - Core** and after any other Lua mod that changes spell effect base
  costs (both log a warning when **R3 - Core** loads after them)
- **R3 - Enchantments Refill**, **R3 - Enchanters Soul Gems**,
  **R3 - Starting Spells** and the ESPs work in any position
  (**R3 - Races & Birthsigns** after other mods that change races or
  birthsigns, if its changes should win)

------------------------------------------------------------

## Requirements

- OpenMW with the openmw.content Lua package (development builds, written
  against Lua API revision 166). Not for the original Morrowind engine
- Morrowind, Tribunal and Bloodmoon
- Tamriel Data and Tamriel Rebuilt are optional

------------------------------------------------------------

## Installation

- Add the mod folder as a data path, or install it with Mod Organizer 2
- Enable the plugins you want, in the load order above
