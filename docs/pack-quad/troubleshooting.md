# Troubleshooting

Use a multimeter on the test points on the underside of the board (see [Specifications](specifications.md#test-points)). "Output" means TP5 (P+) to TP4 (P−). Switch the pack OFF before removing or fitting cells.

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| A red warning light is on | A cell in that pair is fitted backwards: D3 for BT1/BT3, D4 for BT2/BT4 | Switch OFF, check both cells in the pair and fit the backwards one the right way round, + end to the + mark. |
| A cell pair reads low or 0 V just after a cell was fitted backwards | The pair's resettable fuse has not reset yet | Wait a few minutes with the cell the right way round: The fuse resets by itself. |
| Output 0 V; cells read normally | The switch is OFF | Switch ON. |
| Output 0 V; cells read normally; pack warm | Temperature cut-off | Let the pack cool below 56 °C and remove the heat source. |
| Output 0 V; a cell reads 2.80 V or less | Over-discharge cut-off | Connect the PinGoblin 2S Battery Power HAT+ or a charger: The pack switches on once it accepts charge. |
| Output 0 V after a load fault | Over-current or short circuit | Disconnect the load, check the lead and the equipment for a short, then reconnect. |
| Output 0 V; one cell reads 0 V or very low | A cell is missing, dead or deeply discharged | Check that the cell is in place. Replace a cell below 2.0 V. |
| Output 0 V; switch ON, cells normal, P+ to P− 0 V with nothing connected | The 10 A fuse has blown, or a board fault | The fuse is soldered to the board and is not user-serviceable. Contact PinGoblin support. |
| Output drops to 0 V under load | Load above 9 A, or cells unable to supply the current | Reduce the load. Use cells rated 2.6 A or more continuous. |
| Charging stops before full; the 2S Battery Power HAT+ reports charging blocked | One cell reached 4.25 V first: The cells are out of balance | Charge to 8.4 V once to let the balancer work. If it repeats, replace the cells as a matched set. |
| The 2S Battery Power HAT+ reports the battery absent | The switch is OFF, a cut-off has tripped, the lead is not fully plugged in at both ends, or the fuse has blown | Work through the 0 V rows above. |
| The 2S Battery Power HAT+ reports a missing parallel cell | A cell is missing or not making contact | Check all four cells and their holders. |
| Runtime much shorter than expected | Worn, low-capacity or mismatched cells | Compare the cell voltages after a charge. Replace the cells as a matched set. |
| The pack switches off in use and comes back later | Temperature cut-off | Improve the ventilation and keep the pack away from the Raspberry Pi and other heat sources. |
| The pack loses charge over days while unused | The switch was left ON (12 mAh a day) | Switch OFF when unused. Remove the cells for storage over a month. |
| `pingoblin-battery scan` finds no pack | J2 wired wrongly, VCC not connected, I²C not enabled on the host, or the address switches SW2 changed | Check the wiring against the pinout printed beside J2. On a Raspberry Pi, enable I²C with `sudo raspi-config`. Check SW2 against the [address table](i2c.md#address). |
| The I²C monitor reads 0 V or values that make no sense | The switch is OFF or a cut-off has tripped | Switch ON and work through the 0 V rows above. The readings are valid only while the pack is on. |
| A cell is warm while idle, or swells, smells or leaks | Damaged cell | Switch OFF and disconnect. Remove the cells if it is safe to do so, and do not reuse them. |
