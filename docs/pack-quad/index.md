# PinGoblin UPS Pack QUAD User Manual

The PinGoblin UPS Pack QUAD is a protected 2-cell (2S) lithium-ion battery board for 4 × 18650 cells (2S2P). It is the battery for the PinGoblin UPS HAT+, and works with any equipment that takes a 2S lithium-ion battery on an XT30 connector. The protection, balancing, fuse and temperature cut-off are on the pack, next to the cells.

This manual covers board version 1.2, marked "Ver 1.2 (2026)" on the underside.

![PinGoblin UPS Pack QUAD, angled view with the cell holders empty](images/pack-quad-3d.png)

*The holders face opposite ways in pairs: BT4 and BT2 have their + end on the right, BT3 and BT1 on the left. The on/off switch SW1 and the yellow XT30 output socket J1 are on the right-hand edge.*

| Feature | Detail |
| --- | --- |
| Capacity | 6.0 Ah (43.2 Wh) with 3,000 mAh cells |
| Cell protection | Charging stops if any cell reaches 4.25 V; the output switches off if any cell falls to 2.80 V; a cell at 0 V is not charged |
| Over-current protection | The output switches off at 9–17 A, and within 0.4 ms on a short circuit. 10 A fuse at the cells |
| Balancing | A cell that reaches 4.20 V while charging is bled down, so the cells stay matched |
| Temperature cut-off | 2 temperature sensors (RT1, RT2); either one switches the pack off. The pack switches off at 60 °C and back on below 56 °C |
| On/off switch | OFF disconnects the output. ON restores it, even while the pack is plugged into the PinGoblin UPS HAT+ |
| Output | XT30 female connector on the board, 5 A continuous |
| Cell fitting | Cells clip into holders: No soldering |

## What's in the box

| Item | Included |
| --- | --- |
| PinGoblin UPS Pack QUAD board, with cell holders and heat pad fitted | ✓ |
| XT30 male-to-female lead (18 AWG or thicker; right-angle plugs if height is limited or the boards are stacked), to connect the pack to the PinGoblin UPS HAT+ J3 | ✗ |
| 18650 cells (see [Cell requirements](cells.md)) | ✗ |
| Charger, mounting screws | ✗ |

## Contents

- [Installation](installation.md)
- [Operation](operation.md)
- [Troubleshooting](troubleshooting.md)
- [Specifications](specifications.md)
- [Storage, transport and disposal](storage.md)
- [Glossary](glossary.md)
- [Cell requirements](cells.md)
- [Important safety information](safety.md)
