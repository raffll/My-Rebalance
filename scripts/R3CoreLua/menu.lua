-- R3 - Core settings page (Options > Scripts). Values are stored permanently and
-- read by load.lua at startup, so a change applies after restarting the game.
local I = require('openmw.interfaces')
local async = require('openmw.async')
local storage = require('openmw.storage')
local settings = require('scripts.R3CoreLua.settings')
local data = require('scripts.R3CoreLua.data')

I.Settings.registerPage {
    key = settings.PAGE,
    l10n = 'R3Core',
    name = 'page_name',
    description = 'page_description',
}

-- Special settings; every other key in settings.CATEGORIES is a Yes/No group
-- (settings.TOGGLES, default Yes).
local special = {
    [settings.BASE_COSTS] = {
        renderer = 'checkbox', name = 'base_costs_name', description = 'base_costs_description',
        default = true,
    },
    [settings.WALK_SPEED] = {
        renderer = 'select', name = 'walk_speed_name', description = 'walk_speed_description',
        argument = { l10n = 'R3Core', items = { 'vanilla', 'plus25', 'plus50' } },
        default = data.WALK_SPEED_DEFAULT,
    },
    [settings.BARTER_RESET] = {
        renderer = 'select', name = 'barter_reset_name', description = 'barter_reset_description',
        argument = { l10n = 'R3Core', items = { 'hour', 'day', 'month' } },
        default = data.BARTER_RESET_DEFAULT,
    },
    [settings.HIDE_NO_CHARGE] = {
        renderer = 'checkbox', name = 'hide_no_charge_name', description = 'hide_no_charge_description',
        default = true,
    },
    [settings.HEALTH_GAIN] = {
        renderer = 'select', name = 'health_gain_name', description = 'health_gain_description',
        argument = { l10n = 'R3Core', items = { 'vanilla', 'p75', 'p50' } },
        default = data.HEALTH_GAIN_DEFAULT,
    },
    [settings.STATE_HEALTH] = {
        renderer = 'checkbox', name = 'state_health_name', description = 'state_health_description',
        default = true,
    },
}

I.Settings.registerGroup {
    key = settings.PRESET_GROUP,
    page = settings.PAGE,
    l10n = 'R3Core',
    name = 'cat_presets',
    order = 0,
    permanentStorage = true,
    settings = {
        {
            key = settings.PRESET, renderer = 'select', name = 'preset_name',
            description = 'preset_description',
            argument = { l10n = 'R3Core', items = settings.PRESETS },
            default = settings.PRESET_DEFAULT,
        },
    },
}

local defaults = {}   -- setting key -> default (Rebalance preset)
for order, category in ipairs(settings.CATEGORIES) do
    local list = {}
    for _, key in ipairs(category.settings) do
        local s = special[key] or {
            renderer = 'checkbox', name = key .. '_name', description = key .. '_description',
            default = true,
        }
        s.key = key
        defaults[key] = s.default
        list[#list + 1] = s
    end
    I.Settings.registerGroup {
        key = category.key,
        page = settings.PAGE,
        l10n = 'R3Core',
        name = category.name,
        order = order,
        permanentStorage = true,
        settings = list,
    }
end

-- Choosing a preset writes every setting. The settings page shows the new
-- values at once. Changing a single setting later does not change the preset.
local function applyPreset(preset)
    for _, category in ipairs(settings.CATEGORIES) do
        local section = storage.playerSection(category.key)
        for _, key in ipairs(category.settings) do
            local value = defaults[key]
            if preset == 'vanilla' then
                value = settings.VANILLA[key]
                if value == nil then value = false end
            end
            section:set(key, value)
        end
    end
end

storage.playerSection(settings.PRESET_GROUP):subscribe(async:callback(function(_, key)
    if key == settings.PRESET then
        applyPreset(storage.playerSection(settings.PRESET_GROUP):get(settings.PRESET))
    end
end))
