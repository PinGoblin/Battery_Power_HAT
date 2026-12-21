# Important safety information

Lithium-ion cells store a lot of energy. The pack's protection reduces the risks but cannot remove them.

## Actions that cause damage

- **Do not leave a cell in backwards: If a red warning light (D3 or D4) comes on, switch OFF and take the backwards cell out at once. The resettable fuse limits the current, but the cells still get warm.**
- **Do not short the cells, the test points or the XT30 contacts on J1 or the lead.**
- **Do not charge below 0 °C or above 45 °C: The pack does not block cold charging, and charging a frozen cell damages it permanently.**
- **Do not fit damaged, dented, swollen or leaking cells, or cells with torn wraps.**
- **Do not bridge or replace the fuse: It is soldered to the board and is not user-serviceable. Contact PinGoblin support.**
- **Do not connect J2 pin 2 (VCC) to 5 V on a Raspberry Pi: It sets the I²C voltage, and 5 V can damage the Pi.**
- **Do not fit paired cells more than 0.1 V apart: They pass a large current between them the moment they are fitted.**

## Use

- Switch the pack OFF before fitting or removing cells, before connecting it, and for storage and transport.
- Charge only with the PinGoblin 2S Battery Power HAT+ or a 2S lithium-ion charger (see [Installation](installation.md#other-equipment)), on a non-flammable surface, away from anything that can burn.
- Do not cover the pack or seal it in a box without ventilation. Keep it out of direct sun and hot cars.
- The pack is a bare board: Fit it inside an enclosure that keeps out metal objects and liquids.
- Keep the pack away from children and pets. Do not open, crush, puncture or burn cells.

## In an emergency

If the pack gets hot, smells, smokes or hisses, or a cell swells: Disconnect it if it is safe to do so, move away and let it cool in a safe place. Do not reuse those cells.
