# Specifications

| Parameter | Value |
| --- | --- |
| Board version | 1.2 (marked "Ver 1.2 (2026)" on the underside) |
| Cells | 2 × 18650 lithium-ion (2S1P), not included |
| Pack voltage | 5.6–8.4 V (7.2 V nominal) |
| Capacity | 3.0 Ah (21.6 Wh) with 3,000 mAh cells |
| Recommended charge | CC/CV, 8.2–8.4 V, 2 A or less. PinGoblin 2S Power HAT+: 8.2 V at 1.5 A |
| Continuous discharge current | 5 A |
| Output | XT30 female socket on the board (J1), keyed |
| Lead to the PinGoblin 2S Power HAT+ | XT30 male-to-female, 18 AWG or thicker (not included). Right-angle plugs where height is limited |
| Cell over-charge / over-discharge cut-off | 4.25 V / 2.80 V per cell |
| Over-current cut-off | 9–17 A discharge; 10 A charge; short circuit off within 0.4 ms |
| Fuse | 10 A, fast-acting, at the cells; soldered, not user-serviceable |
| Balancing | On above 4.20 V per cell, off below 4.19 V; 15 mA |
| Temperature cut-off | Off at 58.8–62.0 °C (60.4 °C typical); on again at 54.2–57.2 °C (55.7 °C typical) |
| Self-drain | Switch ON: 0.51 mA. Switch OFF: 0.3 mA |
| Warning lights | D3 (cell 1) and D4 (cell 2), red: On when that cell is fitted backwards |
| I²C monitor | Pack voltage 0–36 V (1.25 mV steps), current ±16 A (0.5 mA steps) and power. Measured at the cells, before the fuse |
| I²C header (J2) | 4-pin, 2.54 mm, vertical: 1 GND, 2 VCC, 3 SDA, 4 SCL. VCC 3.3–5 V from the host, under 1 mA; 10 kΩ pull-ups to VCC |
| I²C address | 0x41 as supplied; 0x40, 0x44 or 0x45 set by the switches SW2 on the underside |
| Operating and charging temperature | 0–45 °C; no cold-charging limit |
| Storage temperature | −20 °C to 45 °C up to a month; 10–25 °C long term |
| Size | 90 × 49 mm board; height 21 mm with cells fitted; 4 × M2.5 mounting holes |

## Board layout

![Top view of the pack with the holders, RT1, D3, D4, J2, SW1, J1, Q1/Q2 and the mounting holes labelled](images/pack-dual-top.png)

| Item | Description |
| --- | --- |
| Cell holders BT1 and BT2 | Hold the cells. The + end of each holder is marked, and the − end has the spring. The holders face opposite ways |
| SW1 | ON connects the output and runs the temperature monitor; OFF disconnects the output. ON and OFF are marked beside the switch |
| J1 | XT30 female output socket. Keyed: The plug fits only one way round |
| RT1 | Temperature sensor between the cells |
| Heat pad | Fitted between the cells |
| Q1, Q2 | Protection switches: They disconnect the output when a cut-off operates |
| D3, D4 | Red warning lights for cell 1 (BT1) and cell 2 (BT2): On when that cell is fitted backwards |
| J2 | I²C monitor header: 1 GND, 2 VCC, 3 SDA, 4 SCL. The pinout is printed beside it. See [I²C monitor](i2c.md) |
| SW2 | I²C address switches, on the underside. See [Address](i2c.md#address) |
| F1 | 10 A fuse, on the underside, not user-serviceable |

## Test points

The test points are gold pads on the underside of the board.

![Underside of the pack with test points TP1–TP5, the fuse F1, the I²C address switches SW2 and the manual QR code labelled](images/pack-dual-bottom.png)

| Test points | Reading |
| --- | --- |
| TP2 (B_MID) and TP1 (B−) | Cell 1 |
| TP3 (B+) and TP2 (B_MID) | Cell 2 |
| TP3 (B+) and TP1 (B−) | The cells together, before the protection |
| TP5 (P+) and TP4 (P−) | The pack output, after the protection and the fuse |

If the cells read normally but the output reads 0 V, the protection, the temperature cut-off or the switch is holding the pack off.
