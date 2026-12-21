# Operation

## Switch

| Use | Switch position | Current drain |
| --- | --- | --- |
| Normal use | ON | 0.56 mA |
| Unused for more than a few days | OFF | 0.3 mA |
| Unused for more than a month | OFF, cells removed | – |

Switching ON restores the output immediately.

## Warning lights

Each cell pair has a red warning light on the left-hand edge of the board: D3 for the cell 1 pair (BT1 and BT3) and D4 for the cell 2 pair (BT2 and BT4). "RED = Cell Backwards" is printed beside them.

| Light | Meaning | Action |
| --- | --- | --- |
| Off | Normal | – |
| Red | A cell in that pair is fitted backwards | Switch OFF, check both cells in the pair, take out the backwards one and fit it the right way round |

The lights work whether the switch is ON or OFF.

A backwards cell in a pair is connected straight across its partner. The pair's resettable fuse (F2 or F3) limits the current within seconds. The cells may get warm. Once the cell is out, the fuse cools and resets by itself within a few minutes: Nothing needs replacing.

## I²C monitor

The pack reports its voltage, current and power over I²C on J2. See [I²C monitor](i2c.md).

## Automatic cut-offs

The pack switches off automatically in these cases. None of them damages the pack.

| Event | Threshold | Response | Reset |
| --- | --- | --- | --- |
| Cell full | Any cell at 4.25 V | Charging stops; discharge still works | Automatic, once the cell falls back |
| Cell empty | Any cell at 2.80 V (pack 5.6 V) | Output off | Connect a charger: The pack switches on once it accepts charge |
| Over-current | 9–17 A | Output off | Automatic, once the load is removed or charging starts |
| Short circuit | – | Output off within 0.4 ms | Remove the short: The pack recovers by itself |
| Charge over-current | 10 A into the pack | Charging stops | Automatic, once the charger is removed |
| Too hot | 60 °C at a sensor | Whole pack off | Automatic, below 56 °C |
| Cell missing or at 0 V | – | Output stays off | Fit a good cell |

On the PinGoblin 2S Battery Power HAT+, the software shuts the Raspberry Pi down at 5 % charge or 6.2 V under load, well before the pack's own 5.6 V cut-off.

## Balancing

While charging, a cell that reaches 4.20 V is bled at 35 mA until it falls below 4.19 V. At the PinGoblin 2S Battery Power HAT+ default charge of 8.2 V (4.10 V per cell), balancing acts only when the cells have drifted 0.1 V or more apart. Balancing cannot correct a badly mismatched or failing cell.

## Temperature

The 60 °C cut-off is a safety limit, not a normal operating point. If it trips, improve the ventilation, reduce the load or charge current, or move the pack away from heat sources, including the Raspberry Pi.
