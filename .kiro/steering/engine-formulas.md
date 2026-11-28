# OpenMW Engine Formulas

Engine mechanics the R3 changes act on, checked in the OpenMW source (file in
brackets). Use them when writing or checking README claims. If the source
disagrees, the source wins: check it and update this file.

## Character

- Health gained per level = base Endurance x `fLevelUpHealthEndMult`, using
  Endurance after that level's increases. Not retroactive. Starting health =
  (Strength + Endurance) / 2. [`mwmechanics/npcstats.cpp`]
- Armorer skill experience per successful repair with a hammer: skill gain
  entry of Armorer. [`mwmechanics/repair.cpp`, `scripts/omw/skillhandlers.lua`]
- Enchant skill experience per successful soul gem recharge: skill gain entry of
  Enchant. [`mwmechanics/recharge.cpp`]

## Movement

- Walk speed = min + Speed / 100 x (max - min), from `fMinWalkSpeed` /
  `fMaxWalkSpeed` (NPCs, player) and `fMinWalkSpeedCreature` /
  `fMaxWalkSpeedCreature`. [`mwclass/npc.cpp`, `mwclass/creature.cpp`]
- Run speed builds on walk speed. Swim speed = walk or run speed x (1 + 0.01 x
  Swift Swim) x (`fSwimRunBase` + 0.01 x Athletics x `fSwimRunAthleticsMult`).
  [`mwclass/actor.hpp`]
- Levitation speed has its own settings.

## Barter and Travel

- A merchant offers only items its barter services allow and that are not
  equipped. Misc items (soul gems) need Misc barter. Lua cannot change NPC
  services (`servicesOffered` is read-only, no NPC records in `openmw.content`).
  [`mwgui/tradeitemmodel.cpp`, `mwclass/misc.cpp`]
- `fBarterGoldResetDelay`: hours before a merchant's gold returns to its base
  amount. [`mwgui/dialogue.cpp`]
- Travel from an interior cell (guild guides) starts from `fMagesGuildTravel`.
  Exterior travel (silt strider, boat) = distance / `fTravelMult`. Both are
  then x (1 + followers), at least 1, then the barter adjustment (Mercantile,
  disposition). The shown price is not the setting value.
  [`mwgui/travelwindow.cpp`]

## Crime

- Bounty per crime: `iCrimeTresspass`, `iCrimePickPocket`, `iCrimeAttack`,
  `iCrimeKilling`. Theft = item value x `fCrimeStealing` (1.0).
  [`mwmechanics/mechanicsmanagerimp.cpp`]
- Days in prison = bounty / `iDaysinPrisonMod`, at least 1, from the total
  bounty at arrest. [`mwworld/worldimp.cpp`]

## Thievery

- Pickpocket term = (add + 0.2 Agility + 0.1 Luck + Sneak) x fatigue. Chance =
  2 x thief term - victim term, capped at `iPickMaxChance`. The victim term adds
  10 x `fPickPocketMod` x stack value when taking an item.
  [`mwmechanics/pickpocket.cpp`]
- Pickpocketing rolls once per item taken and once more when the window closes.
  [`mwgui/pickpocketitemmodel.cpp`]
- Lockpick chance = (0.2 Agility + 0.1 Luck + Security) x pick quality x fatigue
  + `fPickLockMult` x lock level. Success when a 0-99 roll <= chance. The value
  is in points of chance, not a percentage of it. [`mwmechanics/security.cpp`]
- Disarm chance = (0.2 Agility + 0.1 Luck + Security + `fTrapCostMult` x trap
  spell cost) x probe quality x fatigue. Success when a 0-99 roll <= chance.
  Trap spell cost = stored cost, or the autocalc cost for autocalc spells.
  [`mwmechanics/security.cpp`, `mwmechanics/spellutil.cpp`]

## Alchemy

- Potion strength = alchemy factor x mortar quality x `fPotionStrengthMult`.
  Value = strength x `iAlchemyMod`. Magnitude = strength / `fPotionT1MagMult` /
  effect base cost. Duration = strength / `fPotionT1DurMult` / effect base cost.
  Apparatus bonuses apply after this, then both are rounded.
  [`mwmechanics/alchemy.cpp`]

## Enchanting

- Item charge grows by `fMagicItemRechargePerSecond` x elapsed time, up to the
  maximum. [`mwmechanics/recharge.cpp`]
- Current charge is stored on the item (cell reference, save game). -1 means
  never used: full, following the maximum. Placed references can carry an
  explicit charge (`XCHG`). Lua: `itemData.enchantmentCharge` reads -1 as the
  maximum, setting it to nil stores -1. [`mwworld/cellref.cpp`,
  `components/esm3/cellref.cpp`, `mwlua/itemdata.cpp`]
- Maximum charge is not stored. Autocalc enchantment: round(sum of effect
  costs, GameEnchantment method, x1.5 on target) x `iMagicItemChargeUse` /
  `iMagicItemChargeStrike` / `iMagicItemChargeOnce` / `iMagicItemChargeConst`.
  Fixed enchantment: its charge field. Lua `enchantment.charge` is only the
  field. [`mwmechanics/spellutil.cpp`, `mwlua/magictypebindings.cpp`]
- GameEnchantment cost does not count magnitude as at least 1, GameSpell does.
  [`mwmechanics/spellutil.cpp`]
- Self-enchant chance = (Enchant - enchant points x `fEnchantmentChanceMult` x
  type multiplier x item count + 0.2 Intelligence + 0.1 Luck) x fatigue, x
  `fEnchantmentConstantChanceMult` for constant effect. Only when enchanting
  yourself. [`mwmechanics/enchanting.cpp`]
- The "not enough charge" box shows `#{sMagicInsufficientCharge}`. The tag is
  replaced by the setting text only when the setting is a string. Any other
  value prints the setting name. A box lasts text length x time per character,
  so an empty string removes it on the next frame. The failure sound still
  plays. [`mwgui/windowmanagerimp.cpp`, `mwgui/messagebox.cpp`,
  `mwmechanics/spellcasting.cpp`]

## Magic

- Spell, scroll and enchantment cost = (average magnitude x 0.1 x duration +
  0.05 x area) x base cost x `fEffectCostMult`, x1.5 on target. Autocalc spells
  use it at runtime. [`mwmechanics/spellutil.cpp`]
- Damage to an attacker hitting someone with Fire, Frost or Lightning Shield =
  `fElementalShieldMult` x shield magnitude x (1 - resist). Resist comes from the
  attacker's Destruction, Willpower, Luck, fatigue, a random roll and elemental
  resistance. [`mwmechanics/combat.cpp`]

## Lua API

- Load scripts run after all content files are parsed, so a plugin's position
  among ESPs does not change what they see. Player storage is loaded before
  them and readable there. [`mwlua/luamanagerimp.cpp`, `engine.cpp`]
- Setting a game setting from Lua: a string becomes a string. A whole number
  becomes an integer unless the existing setting is a float. Other numbers
  become floats. [`mwlua/contentbindings.cpp`]
