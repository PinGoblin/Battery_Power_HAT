# Operation

## Slot lights

Each slot has a green and a red light.

| Green | Red | Meaning |
| --- | --- | --- |
| On | Off | A pack is connected, switched ON and supplying |
| Off | On | The slot is empty, or its pack is OFF or has cut off. Another pack is supplying |
| Off | Off | No pack is supplying: Every pack is OFF, cut off or missing |

The lights work with the adapter's switch ON or OFF.

## Switch

| Switch | Output | Slot lights |
| --- | --- | --- |
| ON | On, after a 10 ms soft start | On |
| OFF | Off | On |

The switch disconnects the output only. To stop all drain, switch every pack OFF.

## Pack drop-out

A pack that is OFF, cut off or missing is bypassed, and the other packs continue to supply the output. The output falls by the voltage of the bypassed pack plus 0.45 V.

| Packs supplying | Output |
| --- | --- |
| 3 | 16.8–25.2 V |
| 2 | 10.8–16.4 V |
| 1 | 4.7–7.5 V |


| Cause | Recovery |
| --- | --- |
| Pack switched OFF | Switch the pack ON |
| Temperature cut-off (60 °C) | By itself, once the pack is below 56 °C |
| Over-current or short circuit | Switch the adapter OFF and ON |
| Pack empty (2.80 V per cell) | Recharge the pack |

## Discharge limits

The adapter has no low-battery cut-off. Each pack switches itself off at 2.80 V per cell. For longer cell life, stop at 3.1 V per cell.

| Packs | Full charge | Recommended minimum | Pack cut-off |
| --- | --- | --- | --- |
| 3 | 25.2 V | 18.6 V | 16.8 V |
| 2 | 16.8 V | 12.4 V | 11.2 V |

Check the lowest input voltage of the device you are powering, and recharge before the output falls below it.

## Current

5 A continuous, with 10 A peaks of up to 200 ms. Higher currents blow the fuse. The packs switch off within 0.4 ms on a short circuit.

## Heat

The bypass diode of an empty or OFF slot dissipates 2 W at 5 A. Mount the adapter with free air flow, away from the packs.
