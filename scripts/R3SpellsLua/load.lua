local content = require('openmw.content')
local core = require('openmw.core')
local vanilla = require('scripts.R3CommonLua.vanilla')
local spells = require('scripts.R3CommonLua.spells')

local function isWhole(f)
    local r = f >= 1 and f or 1 / f
    return math.abs(r - math.floor(r + 0.5)) < 1e-4
end

local function isClean(x)
    return math.abs(x - math.floor(x + 0.5)) < 1e-4
end

local function log(fmt, ...)
    print(('[R3 - Spells Compensation] ' .. fmt):format(...))
end

local function near(a, b)
    return math.abs(a - b) < 1e-4
end

local function effectCost(p, me, base)
    local minM, maxM = 1, 1
    if me.hasMagnitude then
        minM = math.max(1, p.magnitudeMin)
        maxM = math.max(1, p.magnitudeMax)
    end
    local dur = me.hasDuration and p.duration or 1
    if not me.isAppliedOnce then dur = math.max(1, dur) end
    local x = 0.5 * (minM + maxM) * 0.1 * base * dur + 0.05 * p.area * base
    if p.range == content.RANGE.Target then x = x * 1.5 end
    return x
end

local function spellCost(list)
    local total = 0
    for _, t in ipairs(list) do
        total = total + effectCost(t[1], t[2], t[3])
    end
    return total
end

local function warnIfCoreLater()
    pcall(function()
        local files = core.contentFiles
        local c, s = files.indexOf('R3 - Core.omwscripts'), files.indexOf('R3 - Spells Compensation.omwscripts')
        if c and s and c > s then
            log('WARNING: R3 - Core.omwscripts loads after R3 - Spells Compensation.omwscripts; move it before')
        end
    end)
end
local function onContentFilesLoaded()
    warnIfCoreLater()

    local oldBase, factor = {}, {}
    for id, cost in pairs(vanilla.vanillaCosts) do
        local effect = content.magicEffects.records[id]
        if effect and effect.baseCost > 0 and not near(effect.baseCost, cost) then
            oldBase[id] = cost
            factor[id] = cost / effect.baseCost
        end
    end

    local converted, priced, failed = 0, 0, 0
    for _, id in ipairs(spells) do
        local ok, err = pcall(function()
            local spell = content.spells.records[id]
            if not spell then return end
            local before, after = {}, {}
            local touched = false
            for _, e in ipairs(spell.effects) do
                local effectId = tostring(e.id):lower()
                local me = content.magicEffects.records[effectId]
                if me then
                    local snap = {
                        magnitudeMin = e.magnitudeMin, magnitudeMax = e.magnitudeMax,
                        duration = e.duration, area = e.area, range = e.range,
                    }
                    before[#before + 1] = { snap, me, oldBase[effectId] or me.baseCost }
                    local f = factor[effectId]
                    if f then
                        touched = true
                        if me.hasDuration and isWhole(f) then
                            local d = e.duration * f
                            if d >= 1 and isClean(d) then
                                e.duration = math.floor(d + 0.5)
                            end
                        end
                    end
                    after[#after + 1] = { e, me, me.baseCost }
                end
            end
            if not touched then return end
            converted = converted + 1
            if spell.isAutocalc then return end
            local vanillaCalc = spellCost(before)
            if vanillaCalc <= 0 or spell.cost <= 0 then return end
            local newCalc = spellCost(after)
            local compensated = math.max(1, math.floor(spell.cost * newCalc / vanillaCalc + 0.5))
            if compensated ~= spell.cost then
                spell.cost = compensated
                priced = priced + 1
            end
        end)
        if not ok then
            failed = failed + 1
            log('%s: %s', id, tostring(err))
        end
    end
    log('%d spells converted, %d costs compensated, %d failed', converted, priced, failed)
end

return {
    engineHandlers = {
        onContentFilesLoaded = onContentFilesLoaded,
    },
}
