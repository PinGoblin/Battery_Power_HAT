# Installation

**Minimum connections:** 2 matched cells in the holders **(Required)**, and an XT30 male-to-female lead (18 AWG or thicker) from J1 to the PinGoblin 2S Battery Power HAT+ J3, or a 2S charger on J1 **(Required)**.

![Top view of the pack: the + and − (spring) end of each holder, RT1 between the holders, the warning lights D3 and D4 and the I²C header J2 on the left-hand edge, SW1 and J1 on the right-hand edge](images/pack-dual-top.png)

*The holders face opposite ways: In BT2 (top) the + end is on the right; in BT1 (bottom) it is on the left. The − end of each holder has the spring.*

## 1. Fit the cells

1. Switch the pack OFF and disconnect the lead.
2. Check every cell (see [Cell requirements](cells.md)): Between 3.0 V and 4.2 V. The two cells must be within 0.1 V of each other.
3. Check that the heat pad is in place in the slot between the two holders, over the temperature sensor RT1.
4. Fit cell 1 in BT1: Put the − end against the spring, push it in, and press the + end down into the holder, matching the + mark.
5. Fit cell 2 in BT2 the same way. BT2 faces the other way.
    If a red warning light comes on as you fit a cell (D3 for BT1, D4 for BT2), that cell is backwards: Take it out at once and fit it the right way round.
6. Switch the pack ON. Measure the output on the underside test points, TP5 (P+) to TP4 (P−): 6.0–8.4 V. If it reads 0 V, see [Troubleshooting](troubleshooting.md).

![Pack with both cells fitted and the switch ON](images/pack-dual-3d-cells.png)

## 2. Connect it to the PinGoblin 2S Battery Power HAT+

1. Switch the pack OFF.
2. Plug the male end of an XT30 male-to-female lead (18 AWG or thicker) into J1 on the pack, and the female end into J3 on the PinGoblin 2S Battery Power HAT+. Use a lead with right-angle plugs if height is limited or the boards are stacked. The XT30 is keyed: Each plug fits only one way round. Push each plug fully home.
3. Switch the pack ON.
4. When you install the PinGoblin 2S Battery Power HAT+ software, choose this pack:

    ```bash
    sudo power-hat install --pack dual --cell-mah 3000
    ```

    Change `3000` to the capacity printed on one cell. The PinGoblin 2S Battery Power HAT+ then charges the pack to 8.2 V at 1.5 A.

5. Charge the pack fully before first use.

To unplug the lead, pull on the plug, not the wire.

## 3. Connect the I²C monitor (optional)

To read the pack's voltage, current and power from a Raspberry Pi or a microcontroller, connect J2 to the host's I²C pins. See [I²C monitor](i2c.md).

## Other equipment

The pack powers any equipment that works from 5.6–8.4 V, draws 5 A or less continuously, and needs no battery temperature or data wire. Connect it with a lead that has an XT30 male plug at the pack end, 18 AWG or heavier, wired red to +.

To charge it without the PinGoblin 2S Battery Power HAT+, use a 2S lithium-ion CC/CV charger set to 8.2–8.4 V and 2 A or less, with the pack switched ON. Do not use a LiFePO4, lead-acid or NiMH charger. No balance connector is needed.

## Replacing cells

1. Switch the pack OFF and disconnect the lead.
2. Remove each cell by hand: Push it towards the spring, then lift the + end out. Do not lever against the holders: They are bonded to the board.
3. Fit a full new matched set as in step 1. Do not mix new cells with old ones.
