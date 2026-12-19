# Operation

## Slot lights

Each slot has a green and a red light.

| Green | Red | Meaning |
| --- | --- | --- |
| On | Off | A pack is connected, switched ON and supplying |
| Off | On | The slot is empty, or its pack is OFF or has cut off. Another pack is supplying |
| Off | Off | No pack is supplying: Every pack is OFF, cut off or missing |

The lights work with the combiner's switch ON or OFF.

## The switch

| Switch | Output | Slot lights |
| --- | --- | --- |
| ON | On, after a 10 ms soft start | On |
| OFF | Off | On |

The switch turns the output off but leaves the packs connected. To stop all drain, switch every pack OFF.

## When a pack drops out

A pack that is OFF, cut off or missing is bypassed, and the other packs carry on. The output falls by the dropped pack's voltage plus 0.45 V, so the motors slow down.

| Packs supplying | Output |
| --- | --- |
| 3 | 16.8–25.2 V |
| 2 | 10.8–16.4 V |
| 1 | 4.7–7.5 V |

A pack comes back as follows.

| Why it dropped out | How it comes back |
| --- | --- |
| Pack switched OFF | Switch the pack ON |
| Temperature cut-off (60 °C) | By itself, once the pack is below 56 °C |
| Over-current or short circuit | Switch the combiner OFF and ON |
| Pack empty (2.80 V per cell) | Recharge the pack |

## When to stop

The combiner has no low-battery cut-off, and nor does the PinGoblin DRV8874. Each pack switches itself off at 2.80 V per cell. For longer cell life, stop at 3.1 V per cell.

| Packs | Full | Stop at | Packs switch off at |
| --- | --- | --- | --- |
| 3 | 25.2 V | 18.6 V | 16.8 V |
| 2 | 16.8 V | 12.4 V | 11.2 V |

Below 6 V the PinGoblin DRV8874 is outside its rated input. Recharge before a single pack falls this low.

## Current

5 A continuous and 10 A peaks of up to 200 ms: The full rating of the PinGoblin DRV8874 with both motors at their 4.6 A limit. A fault above this blows the fuse. A hard short circuit switches the packs off within 0.4 ms.

## Heat

A slot that is empty or OFF carries the full current through its bypass diode, which runs warm: 2 W at 5 A. Mount the combiner where air can reach it, and keep it away from the packs.
