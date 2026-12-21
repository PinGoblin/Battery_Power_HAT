# Battery requirements

The PinGoblin Battery Pack is the officially supported and recommended pack for use with the Power HAT+, however, the Power HAT+ will accept any 2S lithium-ion pack that meets the below requirements. See the [PinGoblin Battery Pack DUAL](../pack-dual/index.md) and [PinGoblin Battery Pack QUAD](../pack-quad/index.md) manuals for choosing and fitting cells.

| Requirement | Detail |
| --- | --- |
| Chemistry | Lithium-ion, 2 cells in series (2S): 7.2 V nominal, 8.4 V fully charged. |
| Protection | The pack must have its own protection circuit: Over-charge, over-discharge, over-current and short circuit. The board has no cell protection. |
| Connector | XT30 female, + on pad 2 of J3. PinGoblin Battery Pack: Connect to J3 with an XT30 male-to-female lead, 18 AWG or thicker (for example 16 AWG). |
| Discharge rating | 5 A continuous or more, for the board's full 5 A output. |
| Capacity | 1.5 A charge current suits packs of 3,000 mAh or more (`--pack dual`); 2.0 A suits packs of 6,000 mAh or more (`--pack quad`). |

!!! danger "Wrong packs"
    **Do not use with LiFePO4 cells (3.2 V per cell): Use Lithium-ion cells only.** **Ensure third-party battery packs match the polarity of the Male XT30 connector (J3): Reversed battery packs will destroy the Power HAT+.**

## Runtime

| Pack capacity | Usable energy (8.2 V charge) | Runtime at 6 W (Pi 5, typical) | Runtime at 15 W (heavy load) | Charge current and time |
| --- | --- | --- | --- | --- |
| 3.0 Ah (PinGoblin Dual Pack) | 19.5 Wh | 2.7 h | 1.1 h | 1.5 A, 2.5 h |
| 6.0 Ah (PinGoblin Quad Pack) | 39 Wh | 5.5 h | 2.2 h | 2.0 A, 3.5 h |
