# R3 - Spells Rounding: Magnitude Rounding Rules

R3 - Spells Rounding is a separate plugin from R3 - Spells Compensation. At
startup it rounds the magnitude ranges of the listed player spells.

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

## Independence

R3 - Spells Rounding and R3 - Spells Compensation must work in either order.
Rounding changes only magnitude. Compensation changes only duration. Each scales
the stored cost by its own formula ratio, so the results combine.
