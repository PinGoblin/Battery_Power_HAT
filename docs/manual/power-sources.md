# Power sources

**Use a USB-C PD adapter that offers 9 V or 15 V at 3 A (27 W or more).** A 15 V, 3 A (45 W) adapter runs the Pi at its full 5 A and charges the pack at the same time. The official Raspberry Pi 27 W USB-C power supply runs the board at 9 V, 3 A.

The Power HAT+ output will always be 5.1 V regardless of the USB-C adapter used. The source sets the maximum power available to the Pi.

## Adapter power

The adapter powers the Pi first. Any power left over charges the pack. When the Pi needs more than the adapter can supply, the pack makes up the difference and discharges.

| Adapter supply | Input current limit | Power available to Pi | Pi current at 5.1 V |
| --- | --- | --- | --- |
| 15 V, 3 A PD (45 W) | 2.8 A | 25.5 W (output limit) | 5.0 A |
| 9 V, 3 A PD (27 W) | 2.8 A | 22 W | 4.3 A |
| 5 V, 3 A (PD or USB-C 3 A) | 2.8 A | 11 W | 2.2 A |
| 5 V, USB-C 1.5 A | 1.5 A | 6 W | 1.2 A |
| 5 V, no current advertised (plain USB) | 0.5 A | 2 W | 0.4 A |

<table>
<thead>
<tr><th rowspan="2">Adapter supply</th><th colspan="6">Power available to charge packs with Pi at Max. load</th></tr>
<tr><th>Pi 5</th><th>Pi 4</th><th>Zero 2 W</th><th>Zero W</th><th>Pi 500</th><th>Pi 400</th></tr>
</thead>
<tbody>
<tr><td>15 V, 3 A PD (45 W)</td><td>+12 W</td><td>+22.2 W</td><td>+24.7 W</td><td>+24.7 W</td><td>+12 W</td><td>+22.2 W</td></tr>
<tr><td>9 V, 3 A PD (27 W)</td><td>−3.5 W</td><td>+6.7 W</td><td>+9.2 W</td><td>+9.2 W</td><td>−3.5 W</td><td>+6.7 W</td></tr>
<tr><td>5 V, 3 A (PD or USB-C 3 A)</td><td>−14.5 W</td><td>−4.3 W</td><td>−1.8 W</td><td>−1.8 W</td><td>−14.5 W</td><td>−4.3 W</td></tr>
<tr><td>5 V, USB-C 1.5 A</td><td>−19.5 W</td><td>−9.3 W</td><td>−6.8 W</td><td>−6.8 W</td><td>−19.5 W</td><td>−9.3 W</td></tr>
<tr><td>5 V, no current advertised (plain USB)</td><td>−23.5 W</td><td>−13.3 W</td><td>−10.8 W</td><td>−10.8 W</td><td>−23.5 W</td><td>−13.3 W</td></tr>
</tbody>
</table>

<table>
<thead>
<tr><th rowspan="2">Adapter supply</th><th colspan="6">Power available to charge packs with Pi at Idle</th></tr>
<tr><th>Pi 5</th><th>Pi 4</th><th>Zero 2 W</th><th>Zero W</th><th>Pi 500</th><th>Pi 400</th></tr>
</thead>
<tbody>
<tr><td>15 V, 3 A PD (45 W)</td><td>+34.5 W</td><td>+34.9 W</td><td>+36.9 W</td><td>+37 W</td><td>+34.6 W</td><td>+34.9 W</td></tr>
<tr><td>9 V, 3 A PD (27 W)</td><td>+19 W</td><td>+19.4 W</td><td>+21.4 W</td><td>+21.5 W</td><td>+19.1 W</td><td>+19.4 W</td></tr>
<tr><td>5 V, 3 A (PD or USB-C 3 A)</td><td>+8 W</td><td>+8.4 W</td><td>+10.4 W</td><td>+10.5 W</td><td>+8.1 W</td><td>+8.4 W</td></tr>
<tr><td>5 V, USB-C 1.5 A</td><td>+3 W</td><td>+3.4 W</td><td>+5.4 W</td><td>+5.5 W</td><td>+3.1 W</td><td>+3.4 W</td></tr>
<tr><td>5 V, no current advertised (plain USB)</td><td>−1 W</td><td>−0.6 W</td><td>+1.4 W</td><td>+1.5 W</td><td>−0.9 W</td><td>−0.6 W</td></tr>
</tbody>
</table>

Maximum load is the current Raspberry Pi recommends for each model's power supply, at 5.1 V: Pi 5 and Pi 500 5 A (25.5 W), Pi 4 and Pi 400 3 A (15.3 W), Zero 2 W and Zero W 2.5 A (12.8 W). It includes USB devices powered by the Pi. Idle is the Pi running its desktop with nothing in use: Pi 5 3.0 W, Pi 500 2.9 W, Pi 4 and Pi 400 2.6 W, Zero 2 W 0.6 W, Zero W 0.5 W.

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
