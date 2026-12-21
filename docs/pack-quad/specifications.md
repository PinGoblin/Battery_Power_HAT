# Specifications

| Parameter | Value |
| --- | --- |
| Cells | 4 × 18650 lithium-ion (2S2P), not included |
| Pack voltage | 5.6–8.4 V (7.2 V nominal) |
| Capacity | 6.0 Ah (43.2 Wh) with 3,000 mAh cells |
| Recommended charge | CC/CV, 8.2–8.4 V, 4 A or less. PinGoblin 2S Power HAT+: 8.2 V at 2.0 A |
| Continuous discharge current | 5 A |
| Output | XT30 female connector on the board |
| Lead to the PinGoblin 2S Power HAT+ | XT30 male-to-female lead (18 AWG or thicker; thicker means a lower AWG number, such as 16 AWG), not included |
| Cell over-charge / over-discharge cut-off | 4.25 V / 2.80 V per cell |
| Over-current cut-off | 9–17 A discharge; 10 A charge; short circuit off within 0.4 ms |
| Fuse | 10 A, fast-acting, at the cells; soldered, not user-serviceable |
| Resettable fuses | F2 (cell 1 pair) and F3 (cell 2 pair): 5 A hold, 10 A trip, 16 V. They limit the current from a backwards cell and reset by themselves |
| Balancing | On above 4.20 V per cell, off below 4.19 V; 35 mA |
| Temperature cut-off | Off at 58.7–62.1 °C (60.4 °C typical); on again at 54.2–57.2 °C (55.7 °C typical) |
| Self-drain | Switch ON: 0.57 mA. Switch OFF: 0.3 mA |
| Warning lights | D3 (cell 1 pair) and D4 (cell 2 pair), red: On when a cell in that pair is fitted backwards |
| I²C monitor | Pack voltage 0–36 V (1.25 mV steps), current ±16 A (0.5 mA steps) and power. Measured at the cells, before the fuse |
| I²C header (J2) | 4-pin, 2.54 mm, vertical: 1 GND, 2 VCC, 3 SDA, 4 SCL. VCC 3.3–5 V from the host, under 1 mA; 10 kΩ pull-ups to VCC |
| I²C address | 0x41 as supplied; 0x40, 0x44 or 0x45 set by the switches SW2 on the underside |
| Operating and charging temperature | 0–45 °C; no cold-charging limit |
| Storage temperature | −20 °C to 45 °C up to a month; 10–25 °C long term |
| Size | 90 × 97 mm board; height 21 mm with cells fitted; 4 × M2.5 mounting holes |

## Board layout

![Top view of the pack with the holders, RT1, RT2, D3, D4, J2, SW1, J1, Q1/Q2 and the mounting holes labelled](images/pack-quad-top.png)

| Item | Description |
| --- | --- |
| Cell holders BT1 to BT4 | Hold the cells. BT1 and BT3 are the cell 1 pair, BT2 and BT4 the cell 2 pair. The + end of each holder is marked, and the − end has the spring |
| SW1 | ON connects the output and runs the temperature monitor; OFF disconnects the output. ON and OFF are marked beside the switch |
| J1 | Output, XT30 female connector |
| F1 | 10 A fuse, on the underside, not user-serviceable |
| RT1 and RT2 | Temperature sensors between the cells |
| Heat pads | Fitted between the cells |
| Q1, Q2 | Protection switches: They disconnect the output when a cut-off operates |
| D3, D4 | Red warning lights for the cell 1 pair (BT1, BT3) and the cell 2 pair (BT2, BT4): On when a cell in that pair is fitted backwards |
| J2 | I²C monitor header: 1 GND, 2 VCC, 3 SDA, 4 SCL. The pinout is printed beside it. See [I²C monitor](i2c.md) |
| F2, F3 | Resettable fuses for the cell 1 pair and the cell 2 pair, on the underside |
| SW2 | I²C address switches, on the underside. See [Address](i2c.md#address) |

## Test points

The test points are gold pads on the underside of the board.

![Underside of the pack with test points TP1–TP5, the fuses F1, F2 and F3, the I²C address switches SW2 and the manual QR code labelled](images/pack-quad-bottom.png)

| Test points | Reading |
| --- | --- |
| TP2 (B_MID) and TP1 (B−) | Cell 1 pair |
| TP3 (B+) and TP2 (B_MID) | Cell 2 pair |
| TP3 (B+) and TP1 (B−) | The cells together, before the protection |
| TP5 (P+) and TP4 (P−) | The pack output, after the protection and the fuse |

If the cells read normally but the output reads 0 V, the protection, the temperature cut-off or the switch is holding the pack off.
