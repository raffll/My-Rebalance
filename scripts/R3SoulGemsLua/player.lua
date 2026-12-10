local core = require('openmw.core')

return {
    eventHandlers = {
        UiModeChanged = function(data)
            if data.newMode == 'Dialogue' and data.arg then
                core.sendGlobalEvent('r3SoulGemsTopUp', data.arg)
            end
        end,
    },
}
