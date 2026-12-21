# Glossary

| Term | Meaning |
| --- | --- |
| 18650 | A cylindrical lithium-ion cell, 18 mm across and 65 mm long |
| 2S | 2 cells in series: Their voltages add, giving 7.2 V nominal and 8.4 V full |
| 2S2P | 2 pairs in series, each pair of 2 cells in parallel: 4 cells in total, with twice the capacity of one pair |
| B+, B_MID, B− | Test points TP3, TP2 and TP1 on the cells, before the protection |
| Balancing | Bleeding a little current from the fullest cell while charging, so the cells stay at the same voltage |
| CC/CV | Constant current, then constant voltage: The charging method for lithium-ion cells |
| Continuous rating | The current a cell can supply without a break, as opposed to its short peak rating |
| Cut-off | The pack switching itself off to protect the cells |
| Fuse (F1) | A 10 A fuse in the positive path at the cells; it opens on a fault the protection cannot clear |
| I²C | A 2-wire data bus (SDA and SCL) used by the pack's monitor to report its readings to a Raspberry Pi or microcontroller |
| I²C address | The number a host uses to reach one chip on the bus. Set by the switches SW2: 0x41 as supplied |
| I²C monitor | The chip (an INA226) that measures the pack voltage and current, read through the header J2 |
| LiFePO4 | Lithium iron phosphate: A 3.2 V cell chemistry that this pack does not support |
| mAh, Ah | Capacity: The charge a cell or pack holds |
| NMC, NCA | Lithium-ion cell chemistries, 3.6–3.7 V nominal, 4.2 V full, that this pack supports |
| NTC | A temperature sensor whose resistance falls as it warms; RT1 and RT2 on this pack |
| P+, P− | Test points TP5 and TP4 on the pack output, after the protection and the fuse |
| PinGoblin 2S Battery Power HAT+ | The Raspberry Pi battery backup board this pack is designed for |
| Protected cell | A cell with its own protection circuit in its wrap. This pack needs unprotected cells, because it provides the protection |
| Resettable fuse (F2, F3) | A fuse that limits the current on a fault and resets by itself once the fault is removed and it cools. One in each cell pair |
| Short circuit | A direct connection between + and −; the pack switches off within 0.4 ms |
| Warning light | The red lights D3 and D4: Each comes on if a cell in its pair is fitted backwards |
| Wh | Energy: Capacity (Ah) × voltage (V) |
| XT30 | The 2-pin battery connector: Female on the pack (J1), male on the PinGoblin 2S Battery Power HAT+ (J3) |
