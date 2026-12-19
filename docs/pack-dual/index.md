# PinGoblin Battery Pack DUAL User Manual

The PinGoblin Battery Pack DUAL is a protected 2-cell (2S) lithium-ion battery board for 2 × 18650 cells (2S1P). It is the battery for the PinGoblin 2S Battery Power HAT+, and works with any equipment that takes a 2S lithium-ion battery on an XT30 connector. The protection, balancing, fuse and temperature cut-off are on the pack, next to the cells.

This manual covers board version 1.2, marked "Ver 1.2 (2026)" on the underside.

!!! danger "Before you fit cells"
    Read [Important safety information](safety.md).

![PinGoblin Battery Pack DUAL, angled view with the cell holders empty](images/pack-dual-3d.png)

*The two cell holders face opposite ways. The on/off switch SW1 and the yellow XT30 output socket J1 are on the right-hand edge.*

| Feature | Detail |
| --- | --- |
| Capacity | 3.0 Ah (21.6 Wh) with 3,000 mAh cells |
| Cell protection | Charging stops if any cell reaches 4.25 V; the output switches off if any cell falls to 2.80 V; a cell at 0 V is not charged |
| Over-current protection | The output switches off at 9–17 A, and within 0.4 ms on a short circuit. 10 A fuse at the cells |
| Balancing | A cell that reaches 4.20 V while charging is bled down, so the cells stay matched |
| Temperature cut-off | 1 temperature sensor (RT1). The pack switches off at 60 °C and back on below 56 °C |
| On/off switch | OFF disconnects the output. ON restores it, even while the pack is plugged into the PinGoblin 2S Battery Power HAT+ |
| Output | XT30 female socket on the board (J1), 5 A continuous |
| Cell fitting | Cells clip into holders: No soldering |

## What's in the box

| Item | Included |
| --- | --- |
| PinGoblin Battery Pack DUAL board | ✓ |
| 2 × 18650 cells (see [Cell requirements](cells.md)) | ✗ |
| XT30 male-to-female lead, 18 AWG or thicker | ✗ |
| Charger, mounting screws | ✗ |

Cells are not included: Lithium-ion cells cannot be shipped with the board.

## You will also need

| Item | Detail |
| --- | --- |
| 2 × 18650 cells | See [Cell requirements](cells.md) |
| XT30 male-to-female lead | 18 AWG or thicker wire, wired red to + at both ends. Use a lead with right-angle XT30 plugs if height is limited or the boards are stacked |

## Contents

- [Installation](installation.md)
- [Operation](operation.md)
- [Troubleshooting](troubleshooting.md)
- [Specifications](specifications.md)
- [Storage, transport and disposal](storage.md)
- [Glossary](glossary.md)
- [Cell requirements](cells.md)
- [Important safety information](safety.md)
