
local M = {}

M.tiers = {
    [10]  = { { 1, 3 },   { 2, 6 },   { 3, 9 },    { 4, 12 },   { 6, 18 } },
    [5]   = { { 2, 6 },   { 3, 9 },   { 4, 12 },   { 6, 18 },   { 8, 24 } },
    [2]   = { { 3, 9 },   { 4, 12 },  { 6, 18 },   { 8, 24 },   { 10, 30 } },
    [1]   = { { 6, 18 },  { 8, 24 },  { 10, 30 },  { 15, 45 },  { 20, 60 } },
    [0.5] = { { 10, 30 }, { 15, 45 }, { 20, 60 },  { 30, 90 },  { 40, 120 } },
    [0.2] = { { 20, 60 }, { 30, 90 }, { 40, 120 }, { 60, 180 }, { 80, 240 } },
    [0.1] = { { 60, 180 }, { 80, 240 }, { 100, 300 }, { 150, 450 }, { 200, 600 } },
}

local gradeByLetter = { b = 1, c = 2, s = 3, q = 4, e = 5 }

M.damage = {
    damageattribute = true, damagehealth = true, damagemagicka = true,
    damagefatigue = true, damageskill = true,
}

M.noScale = {
    firedamage = true, frostdamage = true, shockdamage = true, poison = true,
}

function M.column(base)
    if base >= math.sqrt(10 * 5) then return 10 end
    if base >= math.sqrt(5 * 2) then return 5 end
    if base >= math.sqrt(2 * 1) then return 2 end
    if base >= math.sqrt(1 * 0.5) then return 1 end
    if base >= math.sqrt(0.5 * 0.2) then return 0.5 end
    if base >= math.sqrt(0.2 * 0.1) then return 0.2 end
    return 0.1
end

function M.grade(id)
    local g = id:lower():match('_([bcsqe])$')
    return g and gradeByLetter[g]
end

function M.target(effectId, grade, effect)
    if M.noScale[effectId] then return nil end
    if M.damage[effectId] then
        return M.tiers[1][grade][1], nil
    end
    if not effect.hasDuration then return nil end
    if not effect.hasMagnitude then
        return nil, M.tiers[M.column(effect.baseCost / 40)][grade][2]
    end
    local t = M.tiers[M.column(effect.baseCost)][grade]
    return t[1], t[2]
end

return M
