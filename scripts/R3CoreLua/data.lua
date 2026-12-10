local M = {}


M.walkSpeed = {
    fMinWalkSpeed = 100,
    fMaxWalkSpeed = 200,
    fMinWalkSpeedCreature = 5,
    fMaxWalkSpeedCreature = 300,
}
M.walkSpeedMult = { vanilla = 1, plus25 = 1.25, plus50 = 1.5 }
M.walkSpeedDefault = 'plus25'
M.barterReset = { hour = 1, day = 24, month = 720 }
M.barterResetDefault = 'month'
M.healthGain = { p75 = 0.075, p50 = 0.05 }
M.healthGainDefault = 'p50'
M.hiddenMessage = 'sMagicInsufficientCharge'

M.effects = {
    ["absorbfatigue"] = 6,
    ["absorbhealth"] = 16,
    ["burden"] = 0.1,
    ["charm"] = 2.5,
    ["damageattribute"] = 24,
    ["damagefatigue"] = 2,
    ["damagemagicka"] = 4,
    ["detectanimal"] = 0.15,
    ["detectenchantment"] = 0.2,
    ["detectkey"] = 0.2,
    ["disintegratearmor"] = 0.6,
    ["disintegrateweapon"] = 1.2,
    ["drainfatigue"] = 0.2,
    ["drainmagicka"] = 0.4,
    ["feather"] = 0.1,
    ["firedamage"] = 8,
    ["fortifyfatigue"] = 0.25,
    ["fortifyskill"] = 4,
    ["frostdamage"] = 8,
    ["lock"] = 24,
    ["open"] = 12,
    ["paralyze"] = 80,
    ["poison"] = 8,
    ["reflect"] = 2.5,
    ["resistblightdisease"] = 0.25,
    ["resistcommondisease"] = 0.1,
    ["resistfire"] = 0.5,
    ["resistfrost"] = 0.5,
    ["resistmagicka"] = 0.5,
    ["resistpoison"] = 0.5,
    ["resistshock"] = 0.5,
    ["restoreattribute"] = 8,
    ["restorefatigue"] = 2.5,
    ["shield"] = 1,
    ["shockdamage"] = 8,
    ["sound"] = 1,
    ["spellabsorption"] = 2.5,
    ["swiftswim"] = 0.5,
}




M.groups = {
    {
        key = "skills",
        skills = {
            armorer = { attribute = "endurance", skillGain = { 1, 1, 1, 1 } },
            enchant = { attribute = "intelligence", skillGain = { 2, 0.1, 5, 0 } },
        },
    },
    {
        key = "travel",
        gmsts = {
            fMagesGuildTravel = 50,
        },
    },
    {
        key = "crime",
        gmsts = {
            iCrimeAttack = 1000,
            iCrimeKilling = 5000,
            iCrimePickPocket = 250,
            iCrimeTresspass = 500,
            iDaysinPrisonMod = 500,
        },
    },
    {
        key = "factionRanks",
        factionRanks = require('scripts.R3CoreLua.factionranks'),
    },
    {
        key = "pickpocket",
        gmsts = {
            fPickPocketMod = 0.001,
            iPickMaxChance = 100,
        },
    },
    {
        key = "locks",
        gmsts = {
            fPickLockMult = -1.25,
        },
    },
    {
        key = "openSpells",
        effects = {
            ["open"] = 12,
        },
        spells = {
            ["great open"] = { cost = 48, effects = { { magnitudeMin = 80, magnitudeMax = 80, duration = 1, area = 0 } } },
            ["ondusi's open door"] = { cost = 24, effects = { { magnitudeMin = 40, magnitudeMax = 40, duration = 1, area = 0 } } },
            ["strong open"] = { cost = 36, effects = { { magnitudeMin = 60, magnitudeMax = 60, duration = 1, area = 0 } } },
        },
        enchantments = {
            ["sc_ekashslocksplitter_en"] = { cost = 72, charge = 72, effects = { { magnitudeMin = 80, magnitudeMax = 100, duration = 1, area = 0 } } },
        },
        books = {
            ["sc_ondusisunhinging"] = 173,
        },
    },
    {
        key = "traps",
        gmsts = {
            fTrapCostMult = -0.75,
        },
        spells = {
            ["trap_fire00"] = { cost = 8, effects = { { magnitudeMin = 2, magnitudeMax = 20, duration = 3, area = 1 } } },
            ["trap_fire_killer"] = { cost = 63, effects = { { magnitudeMin = 20, magnitudeMax = 30, duration = 10, area = 1 } } },
            ["trap_frost00"] = { cost = 8, effects = { { magnitudeMin = 2, magnitudeMax = 20, duration = 3, area = 1 } } },
            ["trap_frost_killer"] = { cost = 63, effects = { { magnitudeMin = 20, magnitudeMax = 30, duration = 10, area = 1 } } },
            ["trap_health00"] = { cost = 13, effects = { { magnitudeMin = 2, magnitudeMax = 20, duration = 3, area = 1 } } },
            ["trap_paralyze00"] = { cost = 21, effects = { { magnitudeMin = 1, magnitudeMax = 1, duration = 10, area = 1 } } },
            ["trap_poison00"] = { cost = 81, effects = { { magnitudeMin = 1, magnitudeMax = 5, duration = 60, area = 1 } } },
            ["trap_poison_killer"] = { cost = 169, effects = { { magnitudeMin = 5, magnitudeMax = 10, duration = 50, area = 1 } } },
            ["trap_shock00"] = { cost = 12, effects = { { magnitudeMin = 2, magnitudeMax = 20, duration = 3, area = 1 } } },
            ["trap_shock_killer"] = { cost = 88, effects = { { magnitudeMin = 20, magnitudeMax = 30, duration = 10, area = 1 } } },
            ["trap_silence00"] = { cost = 61, effects = { { magnitudeMin = 1, magnitudeMax = 1, duration = 30, area = 1 } } },
        },
    },
    {
        key = "weakerPotions",
        gmsts = {
            fPotionStrengthMult = 0.25,
        },
    },
    {
        key = "masterApparatus",
        apparatuses = {
            ["apparatus_sm_alembic_01"] = 8000,
            ["apparatus_sm_calcinator_01"] = 16000,
            ["apparatus_sm_mortar_01"] = 30000,
            ["apparatus_sm_retort_01"] = 5000,
        },
    },
    {
        key = "potionNames",
        potionNames = require('scripts.R3CoreLua.potionnames'),
    },
    {
        key = "noRecharge",
        gmsts = {
            fMagicItemRechargePerSecond = 0,
        },
    },
    {
        key = "selfEnchant",
        gmsts = {
            fEnchantmentChanceMult = 0.6,
        },
    },
    {
        key = "shields",
        gmsts = {
            fElementalShieldMult = 1,
        },
    },
    {
        key = "spellNames",
        spellNames = require('scripts.R3CoreLua.spellnames'),
        gmsts = {
            sEffectSlowFall = "Slowfall",
        },
    },
}
return M
