# Specifications

| Parameter | Value |
| --- | --- |
| Board version | 1.2 (marked "Ver 1.2 (2026)" on the underside) |
| Cells | 2 × 18650 lithium-ion (2S1P), not included |
| Pack voltage | 5.6–8.4 V (7.2 V nominal) |
| Capacity | 3.0 Ah (21.6 Wh) with 3,000 mAh cells |
| Recommended charge | CC/CV, 8.2–8.4 V, 2 A or less. PinGoblin 2S Battery Power HAT+: 8.2 V at 1.5 A |
| Continuous discharge current | 5 A |
| Output | XT30 female socket on the board (J1), keyed |
| Lead to the PinGoblin 2S Battery Power HAT+ | XT30 male-to-female, 18 AWG or thicker (not included). Right-angle plugs where height is limited |
| Cell over-charge / over-discharge cut-off | 4.25 V / 2.80 V per cell |
| Over-current cut-off | 9–17 A discharge; 10 A charge; short circuit off within 0.4 ms |
| Fuse | 10 A, fast-acting, at the cells; soldered, not user-serviceable |
| Balancing | On above 4.20 V per cell, off below 4.19 V; 15 mA |
| Temperature cut-off | Off at 58.8–62.0 °C (60.4 °C typical); on again at 54.2–57.2 °C (55.7 °C typical) |
| Self-drain | Switch ON: 0.50 mA. Switch OFF: 0.3 mA |
| Operating and charging temperature | 0–45 °C; no cold-charging limit |
| Storage temperature | −20 °C to 45 °C up to a month; 10–25 °C long term |
| Size | 90 × 49 mm board; height 21 mm with cells fitted; 4 × M2.5 mounting holes |

## Board layout

![Top view of the pack with the holders, RT1, SW1, J1, Q1/Q2 and the mounting holes labelled](images/pack-dual-top.png)

| Item | Description |
| --- | --- |
| Cell holders BT1 and BT2 | Hold the cells. The + end of each holder is marked, and the − end has the spring. The holders face opposite ways |
| SW1 | ON connects the output and runs the temperature monitor; OFF disconnects the output. ON and OFF are marked beside the switch |
| J1 | XT30 female output socket. Keyed: The plug fits only one way round |
| RT1 | Temperature sensor, under the heat pad between the holders |
| Q1, Q2 | Protection switches: They disconnect the output when a cut-off operates |
| F1 | 10 A fuse, on the underside, not user-serviceable |

## Test points

The test points are gold pads on the underside of the board.

![Underside of the pack with test points TP1–TP5, the fuse F1 and the manual QR code labelled](images/pack-dual-bottom.png)

| Test points | Reading |
| --- | --- |
| TP2 (B_MID) and TP1 (B−) | Cell 1 |
| TP3 (B+) and TP2 (B_MID) | Cell 2 |
| TP3 (B+) and TP1 (B−) | The cells together, before the protection |
| TP5 (P+) and TP4 (P−) | The pack output, after the protection and the fuse |

If the cells read normally but the output reads 0 V, the protection, the temperature cut-off or the switch is holding the pack off.
