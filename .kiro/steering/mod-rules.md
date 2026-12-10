# Remastered Rebalance Redux — Mod Rules

Project rules for R3 (OpenMW). Spell math is in the spell conversion rules.

## 1. Plugins

### Lua plugins (preferred)

- Use Lua for any change the OpenMW Lua content API can make (game settings,
  skills, magic effects, spells, enchantments, potions, books, apparatus, ...).
  Use an ESP only for records Lua cannot reach (creatures, NPCs, mwscript,
  dialogue).
- One `LOAD:` script per plugin, working in `onContentFilesLoaded`. A plugin is
  on when its `.omwscripts` file is enabled. A plugin that must change game
  objects (items, inventories) uses one `GLOBAL:` script instead, and keeps its
  progress in its save data.
- A change to the player's live stats (not records) goes in R3 - Core's
  `PLAYER:` script. It reads its setting live and applies without a restart.
- Only R3 - Core has settings. They are read from player storage at startup and
  apply after a restart. Each Core change is a Yes/No setting (default Yes) or
  a choice list. Off keeps the value the load order provides.
- **Dynamic** plugins (Spells Compensation, Potions Tiering, Enchantments
  Refill) read base costs and records from the game, never from another plugin's results. They must work with or without
  R3 - Core (vanilla base costs then). A missing plugin must never break them.
- Plugins ship together, so data shared by several plugins (the player spell
  list) lives in one common file, not one copy per plugin.
- Plugins that depend on Core's base costs log a warning when Core loads after
  them.
- **Absolute** plugin (Core) sets the R3 value outright.
- Wrap each record change in `pcall`, count results, and end with one log line
  `[R3 - <Name>] ...` (applied / renamed / failed).
- Record ids are lowercase in data tables. Ranges use `content.RANGE`.
- Never edit generated data files by hand. Change the generator and rerun it.
- Syntax-check every Lua file before finishing.

### ESP plugins

- Complementary ESPs of Core hold only the records Lua cannot change.
- R3 - Races & Birthsigns stays one ESP (Lua has no birthsign records), with its
  own README.
- Edit the JSON, then build the ESP with tes3conv. JSON must be UTF-8 without
  BOM (tes3conv rejects a BOM).
- Masters: only what the records need. Plugins must load on Morrowind +
  Tribunal + Bloodmoon unless they change Tamriel Data records.

### Naming

- Plugins: `R3 - <Area> <Function>`, for example `R3 - Spells Compensation`,
  `R3 - Potions Tiering`.
- Complementary ESPs of Core: `R3 - Core - <Part>`, for example
  `R3 - Core - Crime`, `R3 - Core - Merchant Creatures`.

### Record integrity

- Never change a record `id`. Only `name` and data fields.
- Never add records that do not exist in vanilla or Tamriel Data. Exception:
  the `raffll_*` race and birthsign spells of R3 - Races & Birthsigns.
- Tamriel Data spells in an ESP must not use `AUTO_CALCULATE`: set
  `"flags": ""` and an explicit `"cost"`.

### Spell lists

- The spell lists cover every spell (type Spell) the player can get: bought
  from a spell merchant, or added by a book, dialogue or mwscript
  (`Player->AddSpell`).
- Skip developer test scripts. Leave out powers, abilities, curses and
  diseases.
- Spells shared with creatures are listed separately. A spell may appear in
  several lists.

### Settings menu

- Settings have a title only, no description.
- The longest setting title in `l10n/R3Core/en.yaml` ends with one space, so
  it does not touch the control next to it. When titles change, move the
  space to the new longest title.

## 2. READMEs

- Only the root READMEs ship with the mod: `README.md` and
  `README - Races & Birthsigns.md` (its section in `README.md` only points to
  it). Plugin docs are references.
- Read the current file before every edit and change only the agreed part. The
  README is also edited by hand.
- Take every mechanism and formula from the OpenMW source, never from memory.
  Check each claim against it before writing it.
- Describe what the player sees, not only the setting value. Examples: Mages
  Guild travel price x5 (the 10 -> 50 is a base before barter and followers),
  lock penalty in points of chance, not %.
- Do not claim more coverage than the code has (which spells or potions a
  plugin touches).
- Value lists mirror the data files. Update the README in the same change as
  the data.

### Writing style

- Technical, no narrative and no reasoning.
- Plugin names in sentences and bullets are bold (`**R3 - Core**`). Not in
  headings or code blocks. File names stay in backticks.
- One effect per bullet, verb first, with the change as `from A to B` or a
  multiplier. Use `Does NOT` for a change the reader would expect but that
  does not happen. Examples:
  - `- Halves the health gained at level-up, from 10% of Endurance to 5%`
  - `- Makes locks 25% more difficult to pick`
  - `- Raises the price of guild guide travel by 5x`
  - `- Does NOT change theft bounties`
- A bullet may summarize the purpose of a group of values, for example
  `- Nerfs Open spells, scrolls and enchantments: ...`.
- No semicolons.

### Layout

- `## <plugin name>` per plugin (no `.omwscripts` / `.esp` extension), sections
  separated by a 60-dash divider.
- Order (plugin list, sections and load order): Core, its complementary
  ESPs, Potions Tiering, Spells Compensation, Enchantments Refill, Enchanters
  Soul Gems, Starting Spells, Races & Birthsigns, then Load Order,
  Requirements, Installation.
- The intro is one bullet per plugin (`**name** (Lua|ESP) does ...`), followed
  by one sentence on compatibility: the Lua plugins except Core read records
  and base costs from the game. No plugin table, and nothing said twice.
- Core starts with the settings menu as nested bullets: one bullet per menu
  group, and under it one bullet per setting with the setting name in
  backticks, its choices in brackets and its default
  (``  - `Health Gain` (Vanilla, 75%, 50%), default 50%``). No descriptions:
  the sections below explain each change. The menu is followed only by
  "All settings are on by default." and what the two presets set. No
  per-section setting lines.
- `###` per area. Value blocks first, then all bullets at the bottom of the
  section, in order.
- Value blocks: name at column 1, value at column 44, record name at column 80,
  values as `vanilla -> R3`. ESP records use record ids.
- `*Label*` above every value block and table (`*Game Settings*`,
  `*Armorer*`, `*Scroll Prices*`). Keep price and magnitude changes in
  separate blocks.
- Merge two value blocks with no text between them into one, keeping a blank
  line where they met.
- Spell effect lists are grouped by magic school.
- Tier tables are markdown tables, not code blocks.

### Effect value tokens (generated docs)

Rendered as `mag/dur/ft/range [cost]`: magnitude (`n` or `min-max`), `/<n>s`,
`/<n>ft`, `/Touch|/Target|/Self`, cost bracket. In an `A -> B` pair, range,
area and cost are shown on both sides when they differ and on neither when
equal. Magnitude and duration are always shown.

## 2a. Changelog

- `CHANGELOG.md` (repo root) ships with the mod. Every user-visible change gets
  an entry in the same change, under the newest version heading.
- Versions: `## [3.1]`, `## [3.2]`, ... No plugin subheadings. Entries follow
  the README plugin order. An entry for a plugin other than R3 - Core names
  the plugin in its sentence.
- Tags: `[NEW]` new feature, `[CHANGE]` works differently, `[FIX]` was broken,
  `[REMOVE]` gone. One entry per change, written like the README bullets: only
  what changed, no instructions or advice to the player.
- The tag is not part of the sentence. After it comes a full verb-first
  sentence that says what the change does (`[REMOVE] Removes the description
  text shown under each setting in the settings menu`), not a bare noun phrase.
- Each entry stays on one line. Do not wrap it at 80 columns.
- State only the change itself. Leave out context the player already knows
  (existing choices, defaults, minor renames).
- Each entry is one short sentence. Do not list every renamed item or value:
  summarize (`Renames several settings to clearer names`). The README holds
  the details.
- Past entries stay as they are.

## 3. Data Sources

- The tes3conv JSON exports of the masters are read-only references. Never
  edit them. Full load order, later files win: Morrowind, Tribunal, Bloodmoon,
  Patch for Purists, Tamriel_Data, TR_Mainland, TR_Factions, Cyr_Main,
  Sky_Main.
- They are the only source for vanilla and Tamriel Data values.
- The OpenMW source is the only source for engine formulas and the Lua API.
- Generated analysis docs are not committed.
- Python and other non-Lua files never go in the Lua script folder.
