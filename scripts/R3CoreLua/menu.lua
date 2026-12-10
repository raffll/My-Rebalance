local I = require('openmw.interfaces')
local async = require('openmw.async')
local storage = require('openmw.storage')
local settings = require('scripts.R3CoreLua.settings')
local data = require('scripts.R3CoreLua.data')

I.Settings.registerPage {
    key = settings.page,
    l10n = 'R3Core',
    name = 'pageName',
    description = 'pageDescription',
}

local special = {
    [settings.baseCosts] = {
        renderer = 'checkbox', name = 'baseCostsName',
        default = true,
    },
    [settings.walkSpeed] = {
        renderer = 'select', name = 'walkSpeedName',
        argument = { l10n = 'R3Core', items = { 'vanilla', 'plus25', 'plus50' } },
        default = data.walkSpeedDefault,
    },
    [settings.barterReset] = {
        renderer = 'select', name = 'barterResetName',
        argument = { l10n = 'R3Core', items = { 'hour', 'day', 'month' } },
        default = data.barterResetDefault,
    },
    [settings.hideNoCharge] = {
        renderer = 'checkbox', name = 'hideNoChargeName',
        default = true,
    },
    [settings.healthGain] = {
        renderer = 'select', name = 'healthGainName',
        argument = { l10n = 'R3Core', items = { 'vanilla', 'p75', 'p50' } },
        default = data.healthGainDefault,
    },
    [settings.stateHealth] = {
        renderer = 'checkbox', name = 'stateHealthName',
        default = true,
    },
}

I.Settings.registerGroup {
    key = settings.presetGroup,
    page = settings.page,
    l10n = 'R3Core',
    name = 'catPresets',
    order = 0,
    permanentStorage = true,
    settings = {
        {
            key = settings.preset, renderer = 'select', name = 'presetName',
            argument = { l10n = 'R3Core', items = settings.presets },
            default = settings.presetDefault,
        },
    },
}

local defaults = {}
for order, category in ipairs(settings.categories) do
    local list = {}
    for _, key in ipairs(category.settings) do
        local s = special[key] or {
            renderer = 'checkbox', name = key .. 'Name',
            default = true,
        }
        s.key = key
        defaults[key] = s.default
        list[#list + 1] = s
    end
    I.Settings.registerGroup {
        key = category.key,
        page = settings.page,
        l10n = 'R3Core',
        name = category.name,
        order = order,
        permanentStorage = true,
        settings = list,
    }
end

local function applyPreset(preset)
    for _, category in ipairs(settings.categories) do
        local section = storage.playerSection(category.key)
        for _, key in ipairs(category.settings) do
            local value = defaults[key]
            if preset == 'vanilla' then
                value = settings.vanillaValues[key]
                if value == nil then value = false end
            end
            section:set(key, value)
        end
    end
end

storage.playerSection(settings.presetGroup):subscribe(async:callback(function(_, key)
    if key == settings.preset then
        applyPreset(storage.playerSection(settings.presetGroup):get(settings.preset))
    end
end))
