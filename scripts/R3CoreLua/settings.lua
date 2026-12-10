local M = {
    page = 'r3Core',
    baseCosts = 'baseCosts',
    walkSpeed = 'walkSpeed',
    barterReset = 'barterReset',
    hideNoCharge = 'hideNoChargeMessage',
    stateHealth = 'stateHealth',
    healthGain = 'healthGain',
}
M.categories = {
    { key = 'SettingsR3CoreCharacter', name = 'catCharacter', settings = { M.healthGain, M.stateHealth, 'skills' } },
    { key = 'SettingsR3CoreMovement', name = 'catMovement', settings = { M.walkSpeed } },
    { key = 'SettingsR3CoreBarter', name = 'catBarter', settings = { M.barterReset, 'travel' } },
    { key = 'SettingsR3CoreCrime', name = 'catCrime', settings = { 'crime' } },
    { key = 'SettingsR3CoreFactions', name = 'catFactions', settings = { 'factionRanks' } },
    { key = 'SettingsR3CoreThievery', name = 'catThievery',
        settings = { 'pickpocket', 'locks', 'traps', 'openSpells' } },
    { key = 'SettingsR3CoreAlchemy', name = 'catAlchemy', settings = { 'weakerPotions', 'masterApparatus', 'potionNames' } },
    { key = 'SettingsR3CoreEnchanting', name = 'catEnchanting', settings = { 'noRecharge', 'selfEnchant', M.hideNoCharge } },
    { key = 'SettingsR3CoreMagic', name = 'catMagic', settings = { M.baseCosts, 'shields', 'spellNames' } },
}
M.presetGroup = 'SettingsR3CorePresets'
M.preset = 'preset'
M.presets = { 'vanilla', 'rebalance' }
M.presetDefault = 'rebalance'
M.vanillaValues = { [M.walkSpeed] = 'vanilla', [M.barterReset] = 'day', [M.healthGain] = 'vanilla' }
local special = { [M.baseCosts] = true, [M.walkSpeed] = true, [M.barterReset] = true,
    [M.hideNoCharge] = true, [M.stateHealth] = true, [M.healthGain] = true }
M.toggles = {}
for _, c in ipairs(M.categories) do
    for _, key in ipairs(c.settings) do
        if not special[key] then M.toggles[#M.toggles + 1] = key end
    end
end
M.sectionByKey = {}
for _, c in ipairs(M.categories) do
    for _, key in ipairs(c.settings) do M.sectionByKey[key] = c.key end
end
return M
