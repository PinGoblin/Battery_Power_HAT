# Operation

## Switch

SW1 is the slide switch on the right-hand edge, next to J1. ON and OFF are marked beside it.

| Use | Switch position | Current drain |
| --- | --- | --- |
| Normal use | ON | 0.50 mA |
| Unused for more than a few days | OFF | 0.3 mA |
| Unused for more than a month | OFF, cells removed | – |

Switching ON restores the output immediately. After a temperature cut-off, the pack recovers automatically.

## Warning lights

Each cell has a red warning light on the left-hand edge of the board: D3 for cell 1 (BT1) and D4 for cell 2 (BT2). "RED = Cell Backwards" is printed beside them.

| Light | Meaning | Action |
| --- | --- | --- |
| Off | Normal | – |
| Red | That cell is fitted backwards | Switch OFF, take the cell out at once and fit it the right way round |

The lights work whether the switch is ON or OFF. A backwards cell keeps the pack's output off.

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
| Too hot | 60 °C at RT1 | Whole pack off | Automatic, below 56 °C |
| Cell missing or at 0 V | – | Output stays off | Fit a good cell |

On the PinGoblin 2S Battery Power HAT+, the software shuts the Raspberry Pi down at 5 % charge or 6.2 V under load, well before the pack's own 5.6 V cut-off.

## Balancing

While charging, a cell that reaches 4.20 V is bled at 15 mA until it falls below 4.19 V. At the PinGoblin 2S Battery Power HAT+ default charge of 8.2 V (4.10 V per cell), balancing acts only when the cells have drifted 0.1 V or more apart. Balancing cannot correct a badly mismatched or failing cell.

## Temperature

The 60 °C cut-off is a safety limit, not a normal operating point. If it trips, improve the ventilation, reduce the load or charge current, or move the pack away from heat sources, including the Raspberry Pi.
