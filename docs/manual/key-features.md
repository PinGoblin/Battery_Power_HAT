# Key features

| Feature | Detail |
| --- | --- |
| Output | 5.1 V, 5 A continuous, through the 40-pin header. |
| USB-C input | USB Power Delivery: 5 V, 9 V or 15 V, up to 3 A (45 W). |
| Switchover | Seamless switchover. The battery takes over without interruption when the input power is removed. |
| Battery | Any 2S lithium-ion pack with its own protection circuit and an XT30 female plug, connected to J3. Officially supported: PinGoblin Battery Pack DUAL and QUAD. |
| Charging | To 8.2 V (4.1 V per cell) with the software installed. Charge current 1.5 A or 2.0 A, set for the pack. Built-in charge safety timer and temperature regulation. |
| Low-battery cut-off | The output switches off at 2.8 V per cell, with or without the software running. |
| Ship mode | The board disconnects the battery after a shutdown on battery. Battery drain: 11 µA. |
| Output current limit | 7–10 A in the 5.1 V converter. |
| Battery monitoring | Battery voltage and current, input voltage and current, system voltage and charger status, all read by the Pi over I²C. |
| Safe shutdown | The `power-hat` service shuts the Pi down at 5 % charge, then switches the board off. |
| Back-feed protection | The output is protected against current from a supply connected to the Pi's own USB-C port. |
| HAT+ ID EEPROM | Identifies the board to the Pi. |
