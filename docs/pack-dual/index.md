# PinGoblin Battery Pack DUAL User Manual

*This manual covers board version 1.2, marked "Ver 1.2 (2026)"*

The PinGoblin Battery Pack DUAL is a protected 2-cell (2S) lithium-ion battery board for 2 × 18650 cells (2S1P). It powers the PinGoblin 2S Battery Power HAT+ or any equipment that takes a 2S lithium-ion battery on an XT30 connector. Cell protection, balancing, a fuse, a temperature cut-off, a warning light for each cell and an I²C monitor are built in.

!!! danger "Before you fit cells"
    Read [Important safety information](safety.md).

![PinGoblin Battery Pack DUAL, angled view with the cell holders empty](images/pack-dual-3d.png)

*The PinGoblin Dual (2S1P) Protected Battery Pack.*

| Feature | Detail |
| --- | --- |
| Capacity | 3.0 Ah (21.6 Wh) with 3,000 mAh cells |
| Cell protection | Charging stops if any cell reaches 4.25 V; the output switches off if any cell falls to 2.80 V; a cell at 0 V is not charged |
| Over-current protection | The output switches off at 9–17 A, and within 0.4 ms on a short circuit. 10 A fuse at the cells |
| Balancing | Cells above 4.20 V are discharged during charging to keep the cells matched |
| Temperature cut-off | 1 temperature sensor (RT1). The pack switches off at 60 °C and back on below 56 °C |
| On/off switch | OFF disconnects the output. ON restores it, even while the pack is plugged into the PinGoblin 2S Battery Power HAT+ |
| Output | XT30 female socket on the board (J1), 5 A continuous |
| Cell fitting | Cells clip into holders: No soldering |
| Warning lights | A red light (D3 for cell 1, D4 for cell 2) comes on if that cell is fitted backwards |
| I²C monitor | Reports the pack voltage, current and power over I²C on the 4-pin header J2. Works with any I²C host, with or without the PinGoblin 2S Battery Power HAT+. 4 selectable addresses |

## What's in the box

| Item | Included |
| --- | --- |
| PinGoblin Battery Pack DUAL board | ✓ |
| 2 × 18650 cells (see [Cell requirements](cells.md)) | ✗ |
| XT30 male-to-female lead, 18 AWG or thicker | ✗ |
| 4-way jumper lead for the I²C monitor | ✗ |
| Charger, mounting screws | ✗ |

Cells are not included.

## Required items

| Item | Detail |
| --- | --- |
| 2 × 18650 cells | See [Cell requirements](cells.md) |
| XT30 male-to-female lead | 18 AWG or thicker wire, wired red to + at both ends. Use a lead with right-angle XT30 plugs if height is limited or the boards are stacked |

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
