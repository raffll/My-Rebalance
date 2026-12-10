local async = require('openmw.async')
local core = require('openmw.core')
local self = require('openmw.self')
local storage = require('openmw.storage')
local types = require('openmw.types')
local settings = require('scripts.R3CoreLua.settings')

local attributes = types.Actor.stats.attributes
local health = types.Actor.stats.dynamic.health(self)

local section = storage.playerSection(settings.sectionByKey[settings.stateHealth])
local enabled = section:get(settings.stateHealth) ~= false
local last = {}

section:subscribe(async:callback(function(_, key)
    if key == nil or key == settings.stateHealth then
        enabled = section:get(settings.stateHealth) ~= false
        last = {}
    end
end))

local function targetHealth(strength, endurance, level)
    return (strength + endurance) / 2 + (level - 1) * endurance * core.getGMST('fLevelUpHealthEndMult')
end

local function update()
    if not enabled then return end
    local strength = attributes.strength(self).base
    local endurance = attributes.endurance(self).base
    local level = types.Actor.stats.level(self).current
    if last.strength == strength and last.endurance == endurance and last.level == level then return end
    last = { strength = strength, endurance = endurance, level = level }

    local target = targetHealth(strength, endurance, level)
    local change = target - health.base
    if math.abs(change) < 1e-4 then return end
    health.base = target
    if health.current > 0 then
        health.current = math.max(1, health.current + change)
    end
end

return {
    engineHandlers = {
        onUpdate = update,
        onLoad = function() last = {} end,
    },
}
