# PinGoblin Battery Pack QUAD User Manual

*This manual covers board version 1.2, marked "Ver 1.2 (2026)"*

The PinGoblin Battery Pack QUAD is a protected 2-cell (2S) lithium-ion battery board for 4 × 18650 cells (2S2P). It powers the PinGoblin 2S Battery Power HAT+ or any equipment that takes a 2S lithium-ion battery on an XT30 connector. Cell protection, balancing, a fuse, a temperature cut-off, a warning light and a resettable fuse for each cell pair, and an I²C monitor are built in.

![PinGoblin Battery Pack QUAD, angled view with the cell holders empty](images/pack-quad-3d.png)

*The PinGoblin Quad (2S2P) Protected Battery Pack.*

| Feature | Detail |
| --- | --- |
| Capacity | 6.0 Ah (43.2 Wh) with 3,000 mAh cells |
| Cell protection | Charging stops if any cell reaches 4.25 V; the output switches off if any cell falls to 2.80 V; a cell at 0 V is not charged |
| Over-current protection | The output switches off at 9–17 A, and within 0.4 ms on a short circuit. 10 A fuse at the cells |
| Balancing | Cells above 4.20 V are discharged during charging to keep the cells matched |
| Temperature cut-off | 2 temperature sensors (RT1, RT2); either one switches the pack off. The pack switches off at 60 °C and back on below 56 °C |
| On/off switch | OFF disconnects the output. ON restores it, even while the pack is plugged into the PinGoblin 2S Battery Power HAT+ |
| Output | XT30 female connector on the board, 5 A continuous |
| Cell fitting | Cells clip into holders: No soldering |
| Backwards-cell protection | A red light for each cell pair (D3 for cell 1 pair, D4 for cell 2 pair) comes on if any cell in that pair is fitted backwards. A resettable fuse in each pair (F2, F3) limits the current, then resets by itself once the cell is taken out |
| I²C monitor | Reports the pack voltage, current and power over I²C on the 4-pin header J2. Works with any I²C host, with or without the PinGoblin 2S Battery Power HAT+. 4 selectable addresses |

## What's in the box

| Item | Included |
| --- | --- |
| PinGoblin Battery Pack QUAD board, with cell holders and heat pad fitted | ✓ |
| XT30 male-to-female lead (18 AWG or thicker), to connect the pack to the PinGoblin 2S Battery Power HAT+ J3 | ✗ |
| 18650 cells (see [Cell requirements](cells.md)) | ✗ |
| 4-way jumper lead for the I²C monitor | ✗ |
| Charger, mounting screws | ✗ |

## Contents

- [Installation](installation.md)
- [Operation](operation.md)
- [I²C monitor](i2c.md)
- [Troubleshooting](troubleshooting.md)
- [Specifications](specifications.md)
- [Storage, transport and disposal](storage.md)
- [Glossary](glossary.md)
- [Cell requirements](cells.md)
- [Important safety information](safety.md)
