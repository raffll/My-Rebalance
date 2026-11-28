# R3 - Spells & Enchantments Rounding: Magnitude Rounding Rules

R3 - Spells & Enchantments Rounding is a separate plugin from R3 - Spells
Compensation. At startup it rounds the magnitude ranges of the listed player
spells and of every enchantment in the load order.

## Rule (from old R3)

| Condition                  | Rule                                  |
|----------------------------|---------------------------------------|
| Ranged magnitude (min≠max) | each end becomes 1 or a multiple of 5 |
| Fixed magnitude (min=max)  | exempt, kept as is                    |
| Duration                   | exempt, never changed                 |
| Effect without magnitude   | exempt (stored magnitude is not used) |

Each end of a range:

- 1 or less: kept.
- 2: becomes 1.
- 3 or 4: becomes 5.
- 5 and above: nearest multiple of 5 (12 -> 10, 13 -> 15).

Examples: 5-11 -> 5-10, 2-20 -> 1-20, 3-12 -> 5-10, 10-24 -> 10-25.

## Cost

- Autocalc spells: the engine prices them from the rounded magnitudes.
- Non-autocalc spells: `cost = round(cost * newCalc / oldCalc)`, minimum 1,
  with both formula costs at the loaded base costs (same formula as the spell
  conversion rules). A stored cost of 0 stays 0.
- Non-autocalc enchantments: the same ratio for the stored cost and the stored
  charge, so the number of uses stays the same. Values of 0 stay 0.
- The enchantment formula (GameEnchantment) does not count magnitude as at
  least 1, unlike the spell formula (GameSpell).
- Autocalc enchantments: the engine computes cost and maximum charge from the
  rounded magnitudes. Used items in an existing save keep their stored charge.

## Independence

R3 - Spells & Enchantments Rounding and R3 - Spells Compensation must work in
either order.
Rounding changes only magnitude. Compensation changes only duration. Each scales
the stored cost by its own formula ratio, so the results combine.
