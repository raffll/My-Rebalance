local core = require('openmw.core')
local types = require('openmw.types')
local world = require('openmw.world')

local saveVersion = 1
local secondsPerDay = 24 * 60 * 60
local gemRestockMaximum = {
    { 'misc_soulgem_petty', 5 },
    { 'misc_soulgem_lesser', 3 },
    { 'misc_soulgem_common', 2 },
    { 'misc_soulgem_greater', 1 },
    { 'misc_soulgem_grand', 1 },
}

local checked = {}

local function log(fmt, ...)
    print(('[R3 - Enchanters Soul Gems] ' .. fmt):format(...))
end

local function today()
    return math.floor(core.getGameTime() / secondsPerDay)
end

local function isEnchanter(actor)
    if not types.NPC.objectIsInstance(actor) then return false end
    local s = types.NPC.record(actor).servicesOffered
    return s ~= nil and s.Enchanting == true and s.Misc == true
end

local function emptyCount(inventory)
    local n = 0
    for _, gem in ipairs(gemRestockMaximum) do
        for _, item in ipairs(inventory:findAll(gem[1])) do
            if types.Item.itemData(item).soul == nil then n = n + item.count end
        end
    end
    return n
end

local function roll()
    local counts, total = {}, 0
    repeat
        total = 0
        for i, gem in ipairs(gemRestockMaximum) do
            counts[i] = math.random(0, gem[2])
            total = total + counts[i]
        end
    until total > 0
    return counts
end

local function restock(actor)
    local inventory = types.Actor.inventory(actor)
    if not inventory:isResolved() then inventory:resolve() end
    if emptyCount(inventory) > 0 then return 0 end
    local added = 0
    for i, n in ipairs(roll()) do
        local id = gemRestockMaximum[i][1]
        if n > 0 and types.Miscellaneous.records[id] then
            world.createObject(id, n):moveInto(inventory)
            added = added + n
        end
    end
    return added
end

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
        r3SoulGemsTopUp = check,
    },
    engineHandlers = {
        onActorActive = check,
        onSave = function()
            return { version = saveVersion, checked = checked }
        end,
        onLoad = function(data)
            if data and data.version == saveVersion then checked = data.checked or data.stocked or {} end
        end,
    },
}
