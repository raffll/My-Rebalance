# Code Style

Applies to the mod's Lua scripts and l10n files. Python tools in `tools/` keep
Python conventions.

## camelCase Everywhere

All identifiers use camelCase: local variables, functions, table fields,
module fields, event names, storage field keys and l10n keys
(`baseCostsName`, `catCharacter`, `pageDescription`).

## No snake_case

Do NOT use snake_case for any identifier. The only underscores allowed are in
game record ids (`sc_ekashslocksplitter_en`, `misc_soulgem_petty`) and engine
names dictated by OpenMW.

## OpenMW Conventions Win

Names whose form OpenMW dictates keep that form. Settings group keys start
with `Settings` (`SettingsR3CoreCharacter`), because OpenMW logs a warning for
every group key without that prefix (`files/data/scripts/omw/settings/common.lua`).

## Persisted Keys

Setting keys, storage section keys and save data keys follow camelCase too.
Renaming them is allowed even though it resets saved settings or save data.

## No Comments

Do NOT add code comments. The code should be self-explanatory through clear
naming and structure. If existing comments are encountered during edits,
remove them.
