# Remastered Rebalance Redux - TODO

Work that is not in the mod yet, with the values of the removed plugins.

| Item                                | Status                   |
|-------------------------------------|--------------------------|
| R3 - Enchantments                   | portable now             |
| R3 - Creatures                      | blocked: no creature API |
| R3 - Optional - Morag Tong Polished | blocked: mwscript        |
| Hand changes from main              | list only                |

The removed ESP plugins are in git history on branch `3.0`: Enchantments and
Creatures up to `3ad4af2`, Morag Tong Polished up to `2a19792`. Port them as
Lua plugins where the API allows it, following the mod rules in steering.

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

- API: `content.enchantments` exists, so this can be ported now.
- Depends on the spell effect base costs. The values assume the R3 base costs,
  so apply them only when Rebalanced Spell Costs is on, or better, compute
  them like R3 - Spells Compensation does: factor = vanilla base cost / base
  cost in the game (`scripts/R3CommonLua/vanilla.lua`), so Core off changes
  nothing.
- Decide: a fixed value table (as the ESP) or a rule (dynamic, covers other
  mods' enchantments like Spells Compensation does for player spells).
- Tamriel Data records only when Tamriel Data is loaded (skip missing ids).

### Alteration

#### Burden

*Vanilla*
```
sc_fadersleadenflesh_en                     0-50/30s -> 0-250/60s               Scroll of Fader's Leaden Flesh
```

*Tamriel Data*
```
T_Once_BurdenTouch30-35                     30/35s -> 300/35s                   Scroll of Makkun's Heavy Hand
```

#### Feather

*Vanilla*
```
feather_en                                  20/10s -> 40/50s                    Feather Shield, Feather Belt, Feather Ring, Ritualistic Chitin Dagger, Boots of the First Settler, Merxia Vendicci's Signet Ring, Dropped Amulet, Ayleid Ring of Traveling Fowl
ulms juicedaw's feather_en                  50/10s -> 250/20s                   Juicedaw Feather Ring, Runner Talisman
sc_ulmjuicedasfeather_en                    50/240s -> 500/240s                 Scroll of Ulm Juiceda's Feather
```

### Illusion

#### Charm

*Vanilla*
```
sc_didalasknack_en                          0-24/30s -> 0-25/30s                Scroll of Didala's Knack
sc_vaerminaspromise_en                      0-48/60s -> 0-50/60s                Scroll of Vaermina's Promise, Scroll of Vaernima's Promise
```

### Mysticism

#### Detect Animal

*Vanilla*
```
sc_reynosbeastfinder_en                     40-80/10s -> 100-200/20s            Scroll of Reynos' Beast Finder
```

#### Detect Enchantment

*Vanilla*
```
sc_mageseye_en                              40-80/10s -> 100-200/20s            Scroll of The Mage's Eye
```

#### Detect Key

*Vanilla*
```
sc_tevralshawkshaw_en                       40-80/30s -> 100-200/60s            Scroll of Tevral's Hawkshaw
```

### Multi-Effect Enchantments

*Vanilla*
```
sc_balefulsuffering_en                                                          Scroll of Baleful Suffering
    Blind                                   0-25/30s
    Burden                                  0-25/30s -> 0-250/30s
    Demoralize Creature                     0-50/30s
    Demoralize Humanoid                     0-50/30s
    Disintegrate Armor                      5/5s -> 50/5s
    Disintegrate Weapon                     5/5s -> 25/5s
sc_blackstorm_en                                                                Scroll of The Black Storm
    Damage Magicka                          1-10/5s
    Shock Damage                            5-50/2s
    Shock Damage                            0-12/5s -> 0-10/5s
sc_hellfire_en                                                                  Scroll of Hellfire
    Weakness to Fire                        5-12/10s -> 5-10/10s
    Fire Damage                             10-100/1s
    Fire Damage                             2-8/5s -> 1-10/5s
Crescent Moon                                                                   Daedric Crescent
    Disintegrate Armor                      5-30/0s -> 50-300/1s
    Paralyze                                10s
bm_hunterspear                                                                  Spear of the Hunter
    Paralyze                                10s
    Burden                                  50/10s -> 500/10s
    Poison                                  4/5s
black_jinx_en_unique                                                            Black Jinx
    Absorb Attribute                        10-50/120s
    Burden                                  25-100/120s -> 250-1000/120s
sc_FiercelyRoastThyEnemy_en                                                     Scroll of Fiercely Roasting
    Fire Damage                             18-81/5s -> 20-80/5s
    Weakness to Fire                        18-81/5s -> 20-80/5s
saint's shield_en                                                               Saint's Shield
    Feather                                 20/10s -> 100/20s
    Restore Fatigue                         1-10/20s
```

*Tamriel Data*
```
T_Once_FallingBarrier                                                           Scroll of The Falling Barrier
    Shield                                  3/20s -> 6/20s
    Shield                                  4/40s -> 8/40s
```

------------------------------------------------------------

## R3 - Creatures

8 creatures with more magicka, so they can cast their spells at the new base
costs (for example the flame and frost atronachs and the Ascended Sleeper).

- API: blocked. `openmw.content` has no creature records. Options: wait for the
  API, or add the values with a local script (not at load time), or keep a
  small ESP for this one.
- Only needed when R3 - Core's base costs are on. If it stays an ESP it cannot
  follow the setting, a Lua version can.

### Magicka

```
ascended_sleeper                            300 -> 330                          Ascended Sleeper
atronach_flame                              105 -> 170                          Flame Atronach
atronach_flame_az                           105 -> 170                          Flame Atronach
atronach_flame_summon                       105 -> 170                          Flame Atronach
atronach_flame_ttmk                         105 -> 170                          Flame Atronach
atronach_frost                              135 -> 215                          Frost Atronach
atronach_frost_summon                       135 -> 215                          Frost Atronach
atronach_frost_ttmk                         135 -> 215                          Frost Atronach
```

------------------------------------------------------------

## R3 - Optional - Morag Tong Polished

Compatibility patch for the Morag Tong Polished mod: the `R3 - Core - Crime`
writ script (`BILL_MT_calc_legit_kills`, bounty removed per writ 1080 -> 6000)
plus the Neloth writ (`CS_WritNeloth`).

- API: blocked. Lua cannot change mwscript, so it stays an ESP.
- It replaces the same script as `R3 - Core - Crime.esp`. It must load after
  it, or become an alternative version of `R3 - Core - Crime` for Morag Tong
  Polished users.
- The old ESP and JSON were in `optional/` (git history).

```
BILL_MT_calc_legit_kills                    -1080 -> -6000
```

------------------------------------------------------------

## Hand Changes from main

Spells and potions changed by hand in main (`8af8af0`). Values: current -> main.
`*` = not in the player spell list.

### Starting Spells

```
detect_creature -> detect enchantment       50-150/5s -> 50/10s                 Detect Creature -> Detect Enchantment
exhausting touch -> first barrier           5-20/60s/Touch -> 10/30s/Self       Exhausting Touch -> First Barrier
feet of notorgo -> skylamp's shadow         10/90s -> 5-20/30s                  Feet of Notorgo -> Skylamp's Shadow
shield -> weariness                         5/30s/Self -> 10-100/20s/Target     Shield -> Weariness
```

### Spell Values (96)

```
Absorb Fatigue
   Absorb Fatigue                          5-20/30s -> 5-20/3s
   Absorb Fatigue [Ranged]                 5-20/30s -> 5-20/3s
   Energy Leech                            5-20/30s -> 5-20/6s
  *Tap Energy                              20/30s -> 20/3s

Blind
   Crying Eye                              1-10/5s -> 1-10/20s
   Erelvam's Wild Sty                      1-40/10s -> 1-40/20s

Chameleon
   Shadow Form                             6-15/30s -> 10-30/30s

Damage Fatigue
   Doze                                    1-20/2s -> 1-40/1s
   Fleabite                                1-10/2s -> 1-20/1s
   Hornhand                                15-36/2s -> 30-70/1s

Damage Magicka
   Soulpinch                               1-20/2s -> 1-40/1s

Detect Enchantment
   Detect Enchantment                      10/50s -> 50/10s

Detect Key
   Detect Key                              50/25s -> 250/5s
   Tevral's Hawkshaw                       10/50s -> 50/10s

Disintegrate Armor
   Armor Eater                             10-30/10s -> 200-600/1s
   Disintegrate Armor                      6-25/10s -> 60-250/1s
   Fracture Armor                          100/20s -> 1000/2s

Disintegrate Weapon
   Disintegrate Weapon                     6-25/5s -> 30-125/1s
   Iron Eater                              1-25/10s -> 5-125/2s
  *Steel Eater                             5-30/3s -> 25-150/3s
   Weapon Eater                            6-25/5s -> 100-300/1s

Drain Fatigue
  *Dagoth's Bosom                          20/30s -> 200/30s
   Duck                                    200/20s -> 2000/2s
   Exhausting Touch                        5-20/600s -> 25-100/120s
  *Exhaustion                              5-20/90s -> 25-100/180s
   Ordeal of St. Olms                      5-20/600s -> 50-200/60s
   Sleep                                   5-15/300s -> 25-75/60s
  *Weariness                               1-10/1s -> 10-100/20s
   Wearying Touch                          5-20/300s -> 25-100/60s
   Wild Exhaustion                         5-15/600s -> 25-75/120s

Drain Health
   Ash Feast                               3/30s -> 30/3s

Drain Magicka
   Magicka Leech                           6-15/600s -> 5-15/60s
   Rage of Magnus                          60/100s -> 300/20s

Fire Shield
   Strong Fire Shield                      12/30s -> 15/30s

Fortify Fatigue
   Vigor                                   5-20/60s -> 10-40/30s

Fortify Skill
  *Masterful Balanced Armor                15/60s -> 15/15s
  *Masterful Deep Biting                   15/60s -> 15/15s
  *Masterful Denial                        15/60s -> 15/15s
  *Masterful Enterprise                    15/60s -> 15/15s
  *Masterful Fleetness                     15/60s -> 15/15s
  *Masterful Glib Speech                   15/60s -> 15/15s
  *Masterful Hewing                        15/60s -> 15/15s
  *Masterful Horny Fist                    15/60s -> 15/15s
  *Masterful Impaling Thrust               15/60s -> 15/15s
  *Masterful Leaping                       15/60s -> 15/15s
  *Masterful Martial Craft                 15/60s -> 15/15s
  *Masterful Nimble Armor                  15/60s -> 15/15s
  *Masterful Safekeeping                   15/60s -> 15/15s
  *Masterful Smiting                       15/60s -> 15/15s
  *Masterful Stalking                      15/60s -> 15/15s
  *Masterful Stolid Armor                  15/60s -> 15/15s
  *Masterful Stolid Armor                  15/60s -> 15/15s
  *Masterful Sureflight                    15/60s -> 15/15s
  *Masterful Swiftblade                    15/60s -> 15/15s
  *Masterful Transfiguring Wisdom          15/60s -> 15/15s

Frost Shield
   Frost Barrier                           3/10s -> 1-10/10s
   Strong Frost Shield                     12/30s -> 15/30s
   Weak Frost Shield                       6/30s -> 5/30s

Invisibility
   Invisibility                            30s -> 60s

Lightning Shield
   Strong Shock Shield                     12/30s -> 15/30s

Paralyze
  *Paralysis                               6s -> 12s

Reflect
   Distorted Reflection                    20/60s -> 40/30s
   St. Naharine's Shield                   10/20s -> 40/5s

Resist Blight Disease
   Shield of the Armiger                   30/200s -> 100/60s
   Vivec's Mercy                           20/200s -> 50/80s

Resist Common Disease
   Great Resist Common Disease             30/200s -> 100/60s
   Pilgrimage of St. Rosunius              20/200s -> 100/40s
   Resist Common Disease                   10/100s -> 50/20s
   Seryn's Blessing                        20/200s -> 50/80s

Resist Frost
  *Wintery Mantle                          20/60s -> 80/60s

Restore Attribute
   Restore Agility                         5-20/30s -> 5-20/4s
   Restore Endurance                       5-20/30s -> 5-20/4s
   Restore Intelligence                    5-20/30s -> 5-20/4s
   Restore Luck                            5-20/30s -> 5-20/4s
   Restore Personality                     5-20/30s -> 5-20/4s
   Restore Speed                           5-20/30s -> 5-20/4s
   Restore Strength                        5-20/30s -> 5-20/4s
   Restore Willpower                       5-20/30s -> 5-20/4s

Restore Fatigue
   Greater Stamina                         42-78/30s -> 40-80/12s
   Rest of St. Meris                       1-10/20s -> 1-10/8s
   Stamina                                 10-30/30s -> 10-30/12s

Sanctuary
   Father's Hand                           1-40/5s -> 1-40/10s
   Sotha's Grace                           1-20/5s -> 1-20/10s

Shield
   Force Wall                              50/10s -> 100/5s
  *Tsun's Ward                             20/20s -> 40/20s

Shock Damage
   Shockball                               2-40/1s -> 1-20/1s

Sound
  *Cruel Earwig                            5-11/5s -> 15-35/5s
   Dire Earwig                             8-15/15s -> 25-45/5s
   Earwig                                  3-8/15s -> 10-25/5s
   Noise                                   3-8/15s -> 1-10/15s
   Wild Earwig                             1-30/15s -> 1-90/5s

Spell Absorption
   St. Horuscia's Alms                     10/20s -> 40/5s
   Vivec's Feast                           10/20s -> 10/40s

Swift Swim
   Buoyancy                                1/80s -> 20/20s
   Dreugh's Grace                          30/80s -> 120/20s
   Swimmer's Blessing                      5/120s -> 50/30s
```

### Autocalc Switches (10)

```
*Eddard's Wrath                            200 -> auto
 Great Resist Common Disease               auto -> 30
*Paralysis                                 auto -> 6
 Poet's Whim                               auto -> 39
 Resist Common Disease                     auto -> 5
 Resist Paralysis                          300 -> auto
 Seryn's Blessing                          auto -> 20
 Shield of the Armiger                     auto -> 75
 Variable Resist Common Disease            auto -> 16
 Vivec's Mercy                             auto -> 50
```

### Multi-Effect Potions (6)

Tiered by hand in main. The tier rule skips multi-effect potions.

```
p_drain_agility_q                           Spoiled SlowFall Potion -> Spoiled Slowfall Potion
p_drain_endurance_q                         Spoiled SlowFall Potion -> Spoiled Slowfall Potion
T_Com_Potion_FortifyCasting_B               Bargain Fortify Casting
T_Com_Potion_FortifyCasting_C               Cheap Fortify Casting
T_Nor_Potion_DrainAgility_Q                 Spoiled SlowFall Potion -> Spoiled Slowfall Potion
T_Nor_Potion_DrainEndurance_Q               Spoiled SlowFall Potion -> Spoiled Slowfall Potion
```

------------------------------------------------------------

## When a plugin returns

- Add its section to `README.md` (repo root), written by hand.
- Remove its section from this file.
