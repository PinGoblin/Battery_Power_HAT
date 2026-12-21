# Compatibility

The PinGoblin 2S Power HAT+ fits any Raspberry Pi with the standard 40-pin header.

| Raspberry Pi model | Supported | Notes |
| --- | --- | --- |
| Raspberry Pi 5 (all memory sizes) | ✓ | Full output up to 5A. The Pi reads the HAT+ ID automatically. |
| Raspberry Pi 4 Model B | ✓ | Full output up to 5A. Older firmware may not read the HAT+ ID; this does not affect operation. |
| Raspberry Pi 3 Model B / B+ | ✓ | Full output up to 5A. Older firmware may not read the HAT+ ID; this does not affect operation. |
| Raspberry Pi Zero 2 W / Zero W | ✓ | Full output up to 5A. Fit the Zero above the Power HAT+ using the top/middle standoff rows. |
| Raspberry Pi 400 / 500, Compute Modules | ✓ | Full output up to 5A. As the RPI400/500 does not have a standard 40-pin HAT header  manually connect 5.1V, SDA, SCL and GND between the RPI400/500 and the Power HAT+. |

**Operating system:** Raspberry Pi OS Bookworm or later.

## Header pins used

| Pin | Signal | Use |
| --- | --- | --- |
| 2, 4 | 5 V | Power supply to the Pi |
| 1, 17 | 3.3 V | ID EEPROM |
| 3, 5 | I2C1 SDA, SCL | Battery pack charger (0x6B) and USB-C controller (0x28) |
| 27, 28 | ID_SD, ID_SC | HAT+ ID EEPROM (0x50) |
| 18 | GPIO24 | EEPROM write-protect |
| 6, 9, 14, 20, 25, 30, 34, 39 | GND | Ground |

All signals are at 3.3 V.

**Other I2C components:** A component that uses I2C1 can share the bus, as long as it does not use address 0x28 or 0x6B.

**Cases and coolers:** The Raspberry Pi Active Cooler and most low-profile heatsinks fit under the board on 16 mm standoffs. Check the clearance before tightening the screws.
