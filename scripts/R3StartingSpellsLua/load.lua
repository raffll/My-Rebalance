-- R3 - Starting Spells (load script).
-- Moves the starting spell flag from three spells that cost more than 30
-- magicka to existing spells of the same role that cost 5-30, so character
-- creation can pick them. Spell values are not changed. A swap is skipped when
-- either spell is missing or the old one is no longer a starting spell.
local content = require('openmw.content')

-- old starting spell id -> new starting spell id
local SWAPS = {
    ['exhausting touch'] = 'ironhand',
    ['feet of notorgo'] = "skylamp's shadow",
    ['tap energy'] = 'absorb health [ranged]',
}

local function log(fmt, ...)
    print(('[R3 - Starting Spells] ' .. fmt):format(...))
end

local function onContentFilesLoaded()
    local swapped, skipped, failed = 0, 0, 0
    for oldId, newId in pairs(SWAPS) do
        local ok, err = pcall(function()
            local old = content.spells.records[oldId]
            local new = content.spells.records[newId]
            if not old or not new or not old.starterSpellFlag then
                skipped = skipped + 1
                return
            end
            old.starterSpellFlag = false
            new.starterSpellFlag = true
            swapped = swapped + 1
        end)
        if not ok then
            failed = failed + 1
            log('%s -> %s: %s', oldId, newId, tostring(err))
        end
    end
    log('%d starting spells swapped, %d skipped, %d failed', swapped, skipped, failed)
end

return {
    engineHandlers = {
        onContentFilesLoaded = onContentFilesLoaded,
    },
}
