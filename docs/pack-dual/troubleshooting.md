# Troubleshooting

Use a multimeter on the test points on the underside of the board (see [Specifications](specifications.md#test-points)). "Output" means TP5 (P+) to TP4 (P−). Switch the pack OFF before removing or fitting cells.

| Symptom | Possible cause | Action |
| --- | --- | --- |
| Output 0 V; cells read normally | The switch is OFF | Switch ON. |
| Output 0 V; cells read normally; pack warm | Temperature cut-off | Let the pack cool below 56 °C and remove the heat source. |
| Output 0 V; a cell reads 2.80 V or less | Over-discharge cut-off | Connect the PinGoblin 2S Battery Power HAT+ or a charger: The pack switches on once it accepts charge. |
| Output 0 V after a load fault | Over-current or short circuit | Disconnect the load, check the lead and the equipment for a short, then reconnect. The pack recovers by itself. |
| Output 0 V; one cell reads 0 V or very low | A cell is missing, reversed, dead or deeply discharged | Check that the cell is fitted the right way round. Replace a cell below 2.0 V. |
| Output 0 V; switch ON, cells normal, P+ to P− 0 V with nothing connected | The 10 A fuse has blown, or a board fault | The fuse is soldered to the board and is not user-serviceable. Contact PinGoblin support. |
| Output drops to 0 V under load | Load above 9 A, or cells unable to supply the current | Reduce the load. Use cells rated 5 A or more continuous. |
| Charging stops before full; the 2S Battery Power HAT+ reports charging blocked | One cell reached 4.25 V first: The cells are out of balance | Charge to 8.4 V once to let the balancer work. If it repeats, replace the cells as a matched set. |
| The 2S Battery Power HAT+ reports the battery absent | The switch is OFF, a cut-off has tripped, the lead is not fully in at J1 or J3, or the fuse has blown | Push both plugs fully home, then work through the 0 V rows above. |
| Output reads normally at TP5/TP4, but the 2S Battery Power HAT+ sees no battery | Damaged or wrongly wired lead | Check the lead for a broken wire or loose plug, and that it is wired red to + at both ends. Replace it with an XT30 male-to-female lead, 18 AWG or thicker. |
| Runtime much shorter than expected | Worn, low-capacity or mismatched cells | Compare the cell voltages after a charge. Replace the cells as a matched set. |
| The pack switches off in use and comes back later | Temperature cut-off | Improve the ventilation and keep the pack away from the Raspberry Pi and other heat sources. |
| The pack loses charge over days while unused | The switch was left ON (12 mAh a day) | Switch OFF when unused. Remove the cells for storage over a month. |
| A cell is warm while idle, or swells, smells or leaks | Damaged cell | Switch OFF and disconnect. Remove the cells if it is safe to do so, and do not reuse them. |
