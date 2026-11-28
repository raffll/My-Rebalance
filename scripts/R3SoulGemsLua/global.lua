-- R3 - Enchanters Soul Gems (global script).
-- Gives every enchanter NPC that barters misc items a stock of empty soul gems,
-- topped up once per game day when the NPC becomes active or dialogue with it
-- opens. Only NPCs with both
-- the Enchanting service and Misc barter: a merchant only offers items its
-- barter services allow (soul gems are misc items), and Lua cannot change NPC
-- services. Top-ups only add the missing empty gems, so repeated runs are safe.
local core = require('openmw.core')
local types = require('openmw.types')
local world = require('openmw.world')

local VERSION = 1
local DAY = 24 * 60 * 60
-- Empty soul gem record id -> stock kept by each enchanter.
local GEMS = {
    { 'misc_soulgem_petty', 5 },
    { 'misc_soulgem_lesser', 3 },
    { 'misc_soulgem_common', 2 },
}

local stocked = {}   -- NPC object id -> game day of the last top-up

local function log(fmt, ...)
    print(('[R3 - Enchanters Soul Gems] ' .. fmt):format(...))
end

local function today()
    return math.floor(core.getGameTime() / DAY)
end

local function isEnchanter(actor)
    if not types.NPC.objectIsInstance(actor) then return false end
    local s = types.NPC.record(actor).servicesOffered
    return s ~= nil and s.Enchanting == true and s.Misc == true
end

local function emptyCount(inventory, id)
    local n = 0
    for _, item in ipairs(inventory:findAll(id)) do
        if types.Item.itemData(item).soul == nil then n = n + item.count end
    end
    return n
end

-- Returns the number of gems added.
local function topUp(actor)
    local added = 0
    local inventory = types.Actor.inventory(actor)
    if not inventory:isResolved() then inventory:resolve() end
    for _, gem in ipairs(GEMS) do
        local id, target = gem[1], gem[2]
        if types.Miscellaneous.records[id] then
            local missing = target - emptyCount(inventory, id)
            if missing > 0 then
                world.createObject(id, missing):moveInto(inventory)
                added = added + missing
            end
        end
    end
    return added
end

-- Tops up the actor once per game day. Runs when the NPC becomes active and
-- when dialogue with it opens (the NPC may stay active for days).
local function check(actor)
    local ok, err = pcall(function()
        if not actor:isValid() or not isEnchanter(actor) or types.Actor.isDead(actor) then return end
        local day = today()
        if stocked[actor.id] == day then return end
        stocked[actor.id] = day
        local n = topUp(actor)
        if n > 0 then log('%s: %d empty soul gems added', tostring(actor.recordId), n) end
    end)
    if not ok then log('%s: %s', tostring(actor.recordId), tostring(err)) end
end

return {
    eventHandlers = {
        R3SoulGems_TopUp = check,
    },
    engineHandlers = {
        onActorActive = check,
        onSave = function()
            return { version = VERSION, stocked = stocked }
        end,
        onLoad = function(data)
            if data and data.version == VERSION then stocked = data.stocked or {} end
        end,
    },
}
