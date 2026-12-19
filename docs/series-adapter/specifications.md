# Specifications

| Parameter | Value |
| --- | --- |
| Packs | 1–3 PinGoblin Battery Pack DUAL, or 1–3 PinGoblin Battery Pack QUAD (not mixed) |
| Output voltage, 3 packs | 16.8–25.2 V (22.2 V nominal) |
| Output voltage, 2 packs | 11.2–16.8 V, less 0.45 V for the empty slot at 5 A |
| Output voltage, 1 pack | 5.6–8.4 V, less 0.9 V for the 2 empty slots at 5 A |
| Output current | 5 A continuous; 10 A peak (200 ms) |
| Bypass per slot | Schottky diode, 0.45 V at 5 A |
| Fuse | 5 × 20 mm glass, T6.3A (time-lag), 250 V, in a holder with a flip-open lid; user-replaceable |
| Output switch | Switches the output only; 10 ms soft start |
| Output clamp | 26 V stand-off, conducts from 28.9 V |
| Drain from the packs | 2 mA from each pack that is ON, with the adapter's switch ON or OFF |
| Inputs | SLOT 1, SLOT 2, SLOT 3: XT30 male, pin 1 −, pin 2 + |
| Output | OUT: XT30 female, pin 1 −, pin 2 + |
| Leads | XT30 male-to-female, 18 AWG or heavier (not included) |
| Operating temperature | 0–45 °C |
| Mounting | 4 × M2.5 holes |

## Board layout

| Item | What it does |
| --- | --- |
| SLOT 1, SLOT 2, SLOT 3 | Pack inputs, joined in series |
| Slot lights | One green and one red light per slot |
| SW1 | ON connects the output; OFF disconnects it |
| F1 | Fuse holder with a flip-open lid, holding a T6.3A glass fuse |
| OUT | Output |

## Fuse replacement

1. Switch the adapter OFF and disconnect OUT.
2. Flip open the fuse holder lid and lift the fuse out.
3. Fit a new 5 × 20 mm glass fuse, T6.3A (time-lag), 250 V.
4. Close the lid until it latches.

!!! danger "Fuse rating"
    **Fit only a 5 × 20 mm T6.3A fuse.** A larger fuse, a fast-acting fuse or a wire link leaves the leads and the packs without protection.
