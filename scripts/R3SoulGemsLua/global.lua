-- R3 - Enchanters Soul Gems (global script).
-- Gives every enchanter NPC that barters misc items a random stock of empty
-- soul gems. Checked once per game day, when the NPC becomes active or dialogue
-- with it opens: the stock is restocked only when the enchanter has no empty
-- soul gems of the listed types left (all sold). Any empty gems count, also
-- ones the player sold to the enchanter. Only NPCs with both the Enchanting
-- service and Misc barter: a merchant only offers items its barter services
-- allow (soul gems are misc items), and Lua cannot change NPC services.
local core = require('openmw.core')
local types = require('openmw.types')
local world = require('openmw.world')

local VERSION = 1
local DAY = 24 * 60 * 60
-- Empty soul gem record id -> maximum of a random restock (0 to max).
local GEMS = {
    { 'misc_soulgem_petty', 5 },
    { 'misc_soulgem_lesser', 3 },
    { 'misc_soulgem_common', 2 },
    { 'misc_soulgem_greater', 1 },
    { 'misc_soulgem_grand', 1 },
}

local checked = {}   -- NPC object id -> game day of the last check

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

-- Empty soul gems of the listed types in the inventory.
local function emptyCount(inventory)
    local n = 0
    for _, gem in ipairs(GEMS) do
        for _, item in ipairs(inventory:findAll(gem[1])) do
            if types.Item.itemData(item).soul == nil then n = n + item.count end
        end
    end
    return n
end

-- Random counts per gem type, at least one gem in total.
local function roll()
    local counts, total = {}, 0
    repeat
        total = 0
        for i, gem in ipairs(GEMS) do
            counts[i] = math.random(0, gem[2])
            total = total + counts[i]
        end
    until total > 0
    return counts
end

-- Returns the number of gems added.
local function restock(actor)
    local inventory = types.Actor.inventory(actor)
    if not inventory:isResolved() then inventory:resolve() end
    if emptyCount(inventory) > 0 then return 0 end
    local added = 0
    for i, n in ipairs(roll()) do
        local id = GEMS[i][1]
        if n > 0 and types.Miscellaneous.records[id] then
            world.createObject(id, n):moveInto(inventory)
            added = added + n
        end
    end
    return added
end

-- Checks the actor once per game day. Runs when the NPC becomes active and
-- when dialogue with it opens (the NPC may stay active for days).
local function check(actor)
    local ok, err = pcall(function()
        if not actor:isValid() or not isEnchanter(actor) or types.Actor.isDead(actor) then return end
        local day = today()
        if checked[actor.id] == day then return end
        checked[actor.id] = day
        local n = restock(actor)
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
            return { version = VERSION, checked = checked }
        end,
        onLoad = function(data)
            if data and data.version == VERSION then checked = data.checked or data.stocked or {} end
        end,
    },
}
