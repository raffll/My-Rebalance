local core = require('openmw.core')
local types = require('openmw.types')
local vanilla = require('scripts.R3CommonLua.vanilla')

local saveVersion = 2
local enchantedTypes = { types.Weapon, types.Armor, types.Clothing }

local played = {}
local oldMax = {}
local done = {}
local refilled = 0

local function log(fmt, ...)
    print(('[R3 - Enchantments Refill] ' .. fmt):format(...))
end

local function chargeMult(ench)
    local enchantmentType = core.magic.ENCHANTMENT_TYPE
    if ench.type == enchantmentType.CastOnUse then return core.getGMST('iMagicItemChargeUse') end
    if ench.type == enchantmentType.CastOnStrike then return core.getGMST('iMagicItemChargeStrike') end
    return nil
end

local function autocalcCharge(ench, baseOf, magsOf)
    local costMult = core.getGMST('fEffectCostMult')
    local total = 0
    for i, e in ipairs(ench.effects) do
        local me = e.effect
        local minM, maxM = 1, 1
        if me.hasMagnitude then minM, maxM = magsOf(i, e) end
        local dur = me.hasDuration and e.duration or 1
        if not me.isAppliedOnce then dur = math.max(1, dur) end
        local base = baseOf(e)
        local x = (0.5 * (minM + maxM) * 0.1 * base * dur + 0.05 * e.area * base) * costMult
        if x < 0 then x = 0 end
        if e.range == core.magic.RANGE.Target then x = x * 1.5 end
        total = total + x
    end
    return math.floor(total + 0.5) * chargeMult(ench)
end

local function currentMax(ench)
    if not ench.isAutocalc then return ench.charge end
    return autocalcCharge(ench, function(e) return e.effect.baseCost end,
        function(_, e) return e.magnitudeMin, e.magnitudeMax end)
end

local function vanillaMax(ench)
    if not ench.isAutocalc then return ench.charge end
    return autocalcCharge(ench,
        function(e)
            local v = vanilla.vanillaCosts[tostring(e.id):lower()]
            if v == nil then return e.effect.baseCost end
            return v
        end,
        function(_, e) return e.magnitudeMin, e.magnitudeMax end)
end

local function begin(saved)
    local n = 0
    local changedAny = false
    played = {}
    local newOld = {}
    for _, ench in pairs(core.magic.enchantments.records) do
        if chargeMult(ench) then
            local id = ench.id:lower()
            local now = currentMax(ench)
            played[id] = now
            local before = saved and saved[id]
            if before == nil then before = vanillaMax(ench) end
            if math.abs(before - now) >= 0.5 then
                newOld[id] = before
                n = n + 1
                changedAny = true
            end
        end
    end
    if changedAny then oldMax, done = newOld, {} end
    return n
end

local function enchantmentOf(item)
    for _, t in ipairs(enchantedTypes) do
        if t.objectIsInstance(item) then
            local id = t.record(item).enchant
            if id and id ~= '' then return core.magic.enchantments.records[id] end
            return nil
        end
    end
    return nil
end

local function check(item)
    if done[item.id] or next(oldMax) == nil then return end
    local ok, err = pcall(function()
        local ench = enchantmentOf(item)
        if not ench then return end
        local old = oldMax[ench.id:lower()]
        if old == nil then return end
        done[item.id] = true
        local data = types.Item.itemData(item)
        if math.abs(data.enchantmentCharge - old) < 0.5 then
            data.enchantmentCharge = nil
            refilled = refilled + 1
        end
    end)
    if not ok then log('%s: %s', tostring(item.recordId), tostring(err)) end
end

local function checkInventory(inventory)
    if next(oldMax) == nil then return end
    local ok, resolved = pcall(function() return inventory:isResolved() end)
    if ok and not resolved then return end
    for _, item in ipairs(inventory:getAll()) do check(item) end
end

local pending = 0

return {
    engineHandlers = {
        onInit = function()
            pending = begin(nil)
        end,
        onLoad = function(data)
            if data and data.version == saveVersion then
                oldMax, done = data.oldMax or {}, data.done or {}
                pending = begin(data.played)
            else
                pending = begin(nil)
            end
        end,
        onSave = function()
            return { version = saveVersion, played = played, oldMax = oldMax, done = done }
        end,
        onPlayerAdded = function(player)
            checkInventory(types.Actor.inventory(player))
            if pending > 0 then
                log('%d enchantments changed their maximum charge: refilling items that were full (%d so far)',
                    pending, refilled)
            end
        end,
        onActorActive = function(actor)
            checkInventory(types.Actor.inventory(actor))
        end,
        onObjectActive = function(object)
            if types.Container.objectIsInstance(object) then
                checkInventory(types.Container.inventory(object))
            end
        end,
        onItemActive = function(item)
            check(item)
        end,
    },
}
