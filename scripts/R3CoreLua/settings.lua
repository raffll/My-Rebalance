-- Keys of the R3 - Core menu settings, shared by menu.lua (registers them) and
-- load.lua (reads them at startup).
local M = {
    PAGE = 'R3Core',
    BASE_COSTS = 'baseCosts',
    WALK_SPEED = 'walkSpeed',
    BARTER_RESET = 'barterReset',
    HIDE_NO_CHARGE = 'hideNoChargeMessage',
    STATE_HEALTH = 'stateHealth',
    HEALTH_GAIN = 'healthGain',
}
-- Settings page headings, in page order (README order). Each heading is one
-- settings group (storage section `key`); `name` is its l10n key.
M.CATEGORIES = {
    { key = 'SettingsR3CoreCharacter', name = 'cat_character', settings = { M.HEALTH_GAIN, M.STATE_HEALTH, 'skills' } },
    { key = 'SettingsR3CoreMovement', name = 'cat_movement', settings = { M.WALK_SPEED } },
    { key = 'SettingsR3CoreBarter', name = 'cat_barter', settings = { M.BARTER_RESET, 'travel' } },
    { key = 'SettingsR3CoreCrime', name = 'cat_crime', settings = { 'crime' } },
    { key = 'SettingsR3CoreFactions', name = 'cat_factions', settings = { 'factionRanks' } },
    { key = 'SettingsR3CoreThievery', name = 'cat_thievery',
        settings = { 'pickpocket', 'locks', 'openSpells', 'traps' } },
    { key = 'SettingsR3CoreAlchemy', name = 'cat_alchemy', settings = { 'weakerPotions', 'masterApparatus', 'potionNames' } },
    { key = 'SettingsR3CoreEnchanting', name = 'cat_enchanting', settings = { 'noRecharge', 'selfEnchant', M.HIDE_NO_CHARGE } },
    { key = 'SettingsR3CoreMagic', name = 'cat_magic', settings = { M.BASE_COSTS, 'shields', 'spellNames' } },
}
-- Presets group, first on the page. Choosing a preset sets every setting above:
-- Rebalance = the defaults, Vanilla = off (or the vanilla choice).
M.PRESET_GROUP = 'SettingsR3CorePresets'
M.PRESET = 'preset'
M.PRESETS = { 'vanilla', 'rebalance' }
M.PRESET_DEFAULT = 'rebalance'
-- Vanilla value of the settings that are not Yes/No (all others: false).
M.VANILLA = { [M.WALK_SPEED] = 'vanilla', [M.BARTER_RESET] = 'day', [M.HEALTH_GAIN] = 'vanilla' }
-- Yes/No value groups (data.GROUPS keys): every setting on the page except the
-- special ones below.
local SPECIAL = { [M.BASE_COSTS] = true, [M.WALK_SPEED] = true, [M.BARTER_RESET] = true,
    [M.HIDE_NO_CHARGE] = true, [M.STATE_HEALTH] = true, [M.HEALTH_GAIN] = true }
M.TOGGLES = {}
for _, c in ipairs(M.CATEGORIES) do
    for _, key in ipairs(c.settings) do
        if not SPECIAL[key] then M.TOGGLES[#M.TOGGLES + 1] = key end
    end
end
-- Setting key -> storage section.
M.SECTION = {}
for _, c in ipairs(M.CATEGORIES) do
    for _, key in ipairs(c.settings) do M.SECTION[key] = c.key end
end
return M
