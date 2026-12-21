# Power sources

**Use a USB-C PD adapter that offers 9 V or 15 V at 3 A (27 W or more).** A 15 V, 3 A (45 W) adapter runs the Pi at its full 5 A and charges the pack at the same time. The official Raspberry Pi 27 W USB-C power supply runs the board at 9 V, 3 A.

The Power HAT+ output will always be 5.1 V regardless of the USB-C adapter used. The source sets the maximum power available to the Pi.

## Adapter power

The adapter powers the Pi first. Any power left over charges the pack. When the Pi needs more than the adapter can supply, the pack makes up the difference and discharges.

| Adapter supply | Input current limit | Power available to Pi | Pi current at 5.1 V | Power available to charge packs (Pi at 3 W idle / 8 W typical / 25.5 W maximum) |
| --- | --- | --- | --- | --- |
| 15 V, 3 A PD (45 W) | 2.8 A | 25.5 W (output limit) | 5.0 A | +34.5 W / +29.5 W / +12 W |
| 9 V, 3 A PD (27 W) | 2.8 A | 22 W | 4.3 A | +19 W / +14 W / −3.5 W |
| 5 V, 3 A (PD or USB-C 3 A) | 2.8 A | 11 W | 2.2 A | +8 W / +3 W / −14.5 W |
| 5 V, USB-C 1.5 A | 1.5 A | 6 W | 1.2 A | +3 W / −2 W / −19.5 W |
| 5 V, no current advertised (plain USB) | 0.5 A | 2 W | 0.4 A | −1 W / −6 W / −23.5 W |

A negative figure is the power the pack supplies, so the pack discharges while the adapter is connected. A positive figure is the power available for charging; the pack takes at most 12 W (`--pack dual`, 1.5 A) or 16 W (`--pack quad`, 2.0 A).

**5 V adapters are not supported.** Use an adapter that offers 9 V or 15 V at 3 A.

If the pack is flat, switched off or cut off and the Pi draws more than the adapter power, the 5.1 V output switches off. The software warns when the adapter offers less than 9 V, or when the pack discharges while the adapter is connected.

## Recommended adapter power ratings

| Raspberry Pi model | Recommended power supply |
| --- | --- |
| Raspberry Pi 5 | 45 W USB-C PD (15 V, 3 A). A 27 W adapter (9 V, 3 A) covers typical use; above 22 W the pack makes up the difference |
| Raspberry Pi 500 (wired connection, see [Compatibility](compatibility.md)) | 45 W USB-C PD (15 V, 3 A) |
| Raspberry Pi 4 Model B | 27 W USB-C PD (9 V, 3 A) or more |
| Raspberry Pi 400 (wired connection, see [Compatibility](compatibility.md)) | 27 W USB-C PD (9 V, 3 A) or more |
| Raspberry Pi 3 Model B / B+ | 27 W USB-C PD (9 V, 3 A) or more |
| Raspberry Pi Zero 2 W / Zero W | 27 W USB-C PD (9 V, 3 A) or more |

## Battery power

Without the adapter, the full 25.5 W (5 A) is available down to the software shutdown. The pack current increases as the pack voltage falls.

| Pack state | Pack voltage | Power for the Pi | Pack current at 5 A out |
| --- | --- | --- | --- |
| Full (4.10 V per cell) | 8.2 V | 25.5 W | 3.4 A |
| Nominal (3.7 V per cell) | 7.4 V | 25.5 W | 3.7 A |
| Low (3.3 V per cell) | 6.6 V | 25.5 W | 4.2 A |
| Software shutdown (3.1 V per cell) | 6.2 V | 25.5 W | 4.5 A |

At a typical 8 W Pi 5 load, the pack supplies 1.1–1.5 A. Use a pack rated for at least 5 A continuous discharge.
