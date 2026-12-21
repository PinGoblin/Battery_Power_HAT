# Installation

**Minimum connections:** 4 matched cells in the holders **(Required)**, and an XT30 male-to-female lead (18 AWG or thicker) from J1 to the PinGoblin 2S Battery Power HAT+ J3, or a 2S charger on J1 **(Required)**.

![Top view of the pack: the + and − (spring) end of each holder, RT1 and RT2 between the holders, the warning lights D3 and D4 and the I²C header J2 on the left-hand edge, SW1 and J1 on the right-hand edge](images/pack-quad-top.png)

*Cell 1 pair: BT1 and BT3, + end on the left. Cell 2 pair: BT2 and BT4, + end on the right. The − end of each holder has the spring.*

## 1. Fit the cells

1. Switch the pack OFF and disconnect it.
2. Check every cell (see [Cell requirements](cells.md)): Between 3.0 V and 4.2 V. Cells in the same pair (BT1 and BT3, BT2 and BT4) must be within 0.1 V of each other.
3. Check that each heat pad stands on its temperature sensor between the holders.
4. Fit cell 1 in BT1, then its partner in BT3, matching the + marks.
5. Fit cell 2 in BT2, then its partner in BT4. BT2 and BT4 face the other way.
    The cells can go in in any order. If a red warning light comes on as you fit a cell (D3 for the cell 1 pair, D4 for the cell 2 pair), a cell in that pair is backwards: Take it out at once and fit it the right way round. The pair's resettable fuse protects the board and the cells meanwhile, and resets by itself within a few minutes.
6. Switch the pack ON. Measure the output on the underside test points, TP5 (P+) to TP4 (P−): 6.0–8.4 V. If it reads 0 V, see [Troubleshooting](troubleshooting.md).

![Pack with all four cells fitted and the switch ON](images/pack-quad-3d-cells.png)

!!! danger "Matching cells"
    **Cells in the same pair must be within 0.1 V of each other before fitting.** Paired cells are joined directly: When the second cell goes in, current flows between them at once, 5 A for a 0.3 V difference.

## 2. Connect it to the PinGoblin 2S Battery Power HAT+

1. Plug the male end of an XT30 male-to-female lead (18 AWG or thicker) into J1 on the pack, and the female end into J3 on the PinGoblin 2S Battery Power HAT+.
2. When you install the PinGoblin 2S Battery Power HAT+ software, choose this pack:

    ```bash
    sudo power-hat install --pack quad --cell-mah 3000
    ```

    Change `3000` to the capacity printed on one cell. The PinGoblin 2S Battery Power HAT+ then charges the pack to 8.2 V at 2.0 A.

3. Charge the pack fully before first use.

## 3. Connect the I²C monitor (optional)

To read the pack's voltage, current and power from a Raspberry Pi or a microcontroller, connect J2 to the host's I²C pins. See [I²C monitor](i2c.md).

## Other equipment

The pack powers any equipment that works from 5.6–8.4 V, draws 5 A or less continuously, and needs no battery temperature or data wire.

To charge it without the PinGoblin 2S Battery Power HAT+, use a 2S lithium-ion CC/CV charger set to 8.2–8.4 V and 4 A or less, with the pack switched ON. Do not use a LiFePO4, lead-acid or NiMH charger. No balance connector is needed.

## Replacing cells

Switch the pack OFF, disconnect it, remove all the cells and fit a full new matched set. Do not mix new cells with old ones.
