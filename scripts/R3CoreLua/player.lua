-- R3 - Core (player script): State-Based Health (Character > State-Based Health).
-- Keeps the player's maximum health equal to what the base attributes give, at
-- once when base Strength, base Endurance or the level changes:
--   (base Strength + base Endurance) / 2
--   + (level - 1) x base Endurance x fLevelUpHealthEndMult
-- Base attributes leave out Fortify, Drain and Damage effects. Fortify Health is
-- a separate modifier and stays on top. Damage taken is kept: current health
-- moves by the same amount as the maximum (at least 1, never revives).
-- Replaces Talrivian's State-Based HP Mod (mwscript, current attributes).
local async = require('openmw.async')
local core = require('openmw.core')
local self = require('openmw.self')
local storage = require('openmw.storage')
local types = require('openmw.types')
local settings = require('scripts.R3CoreLua.settings')

local attributes = types.Actor.stats.attributes
local health = types.Actor.stats.dynamic.health(self)

local section = storage.playerSection(settings.SECTION[settings.STATE_HEALTH])
local enabled = section:get(settings.STATE_HEALTH) ~= false
local last = {}   -- strength, endurance, level the last check saw

section:subscribe(async:callback(function(_, key)
    if key == nil or key == settings.STATE_HEALTH then
        enabled = section:get(settings.STATE_HEALTH) ~= false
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
