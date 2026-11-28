-- R3 - Enchanters Soul Gems (player script).
-- Asks the global script to top up an enchanter when dialogue with it opens,
-- so the stock also refreshes while the NPC stays loaded (e.g. waiting in the shop).
local core = require('openmw.core')

return {
    eventHandlers = {
        UiModeChanged = function(data)
            if data.newMode == 'Dialogue' and data.arg then
                core.sendGlobalEvent('R3SoulGems_TopUp', data.arg)
            end
        end,
    },
}
