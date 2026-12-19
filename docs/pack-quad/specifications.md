# Specifications

| Parameter | Value |
| --- | --- |
| Cells | 4 × 18650 lithium-ion (2S2P), not included |
| Pack voltage | 5.6–8.4 V (7.2 V nominal) |
| Capacity | 6.0 Ah (43.2 Wh) with 3,000 mAh cells |
| Recommended charge | CC/CV, 8.2–8.4 V, 4 A or less. PinGoblin UPS HAT+: 8.2 V at 2.0 A |
| Continuous discharge current | 5 A |
| Output | XT30 female connector on the board |
| Lead to the PinGoblin UPS HAT+ | XT30 male-to-female lead (18 AWG or thicker; thicker means a lower AWG number, such as 16 AWG), not included. Right-angle plugs where height is limited |
| Cell over-charge / over-discharge cut-off | 4.25 V / 2.80 V per cell |
| Over-current cut-off | 9–17 A discharge; 10 A charge; short circuit off within 0.4 ms |
| Fuse | 10 A, fast-acting, at the cells; soldered, not user-serviceable |
| Balancing | On above 4.20 V per cell, off below 4.19 V; 35 mA |
| Temperature cut-off | Off at 58.7–62.1 °C (60.4 °C typical); on again at 54.2–57.2 °C (55.7 °C typical) |
| Self-drain | Switch ON: 0.56 mA. Switch OFF: 0.3 mA |
| Operating and charging temperature | 0–45 °C; no cold-charging limit |
| Storage temperature | −20 °C to 45 °C up to a month; 10–25 °C long term |
| Size | 90 × 97 mm board; height 21 mm with cells fitted; 4 × M2.5 mounting holes |

## Board layout

![Top view of the pack with the holders, RT1, RT2, SW1, J1, Q1/Q2 and the mounting holes labelled](images/pack-quad-top.png)

| Item | What it does |
| --- | --- |
| Cell holders BT1 to BT4 | Hold the cells. BT1 and BT3 are the cell 1 pair, BT2 and BT4 the cell 2 pair. The + end of each holder is marked, and the − end has the spring |
| SW1 | ON connects the output and runs the temperature monitor; OFF disconnects the output. ON and OFF are marked beside the switch |
| J1 | Output, XT30 female connector |
| F1 | 10 A fuse, on the underside, not user-serviceable |
| RT1 and RT2 | Temperature sensors, under the heat pads between the cells |
| Q1, Q2 | Protection MOSFETs: They switch the output off when a cut-off trips |

## Test points

The test points are gold pads on the underside of the board.

![Underside of the pack with test points TP1–TP5, the fuse F1 and the manual QR code labelled](images/pack-quad-bottom.png)

| Measure between | Reads |
| --- | --- |
| TP2 (B_MID) and TP1 (B−) | Cell 1 pair |
| TP3 (B+) and TP2 (B_MID) | Cell 2 pair |
| TP3 (B+) and TP1 (B−) | The cells together, before the protection |
| TP5 (P+) and TP4 (P−) | The pack output, after the protection and the fuse |

If the cells read normally but the output reads 0 V, the protection, the temperature cut-off or the switch is holding the pack off.
