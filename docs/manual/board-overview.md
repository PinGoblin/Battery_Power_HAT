# Board overview


![PinGoblin 2S Battery Power HAT+ top view with labelled connectors, controls and key components](images/power-hat-top.png)

*The 40-pin header J2 is fitted underneath; only its pins show on top.*

## Connectors, controls and indicators

| Label | Item | Description |
| --- | --- | --- |
| J1 | USB-C input **(Required)** | Connect the USB-C PD adapter here. Power only, no data. |
| J2 | 40-pin header **(Required)** | Connects to the Raspberry Pi. Supplies 5.1 V and carries I²C. |
| J3 | Battery connector, XT30 male **(Required)** for battery backup | Takes an XT30 female plug: Pad 1 GND (−), pad 2 battery (+). PinGoblin Battery Pack: Connect it with an XT30 male-to-female lead (18 AWG or thicker). |
| SW1 | Power button, marked QON | Press briefly: Wakes the board from ship mode. Hold for 12 s: Resets power to the Pi. |
| D2 | Green LED, marked CHG | On: Charging. Off: Charge complete, or no input. Blinking: Charge fault. |
| D3 | Green LED, marked PWR | On: The 5.1 V output to the Pi is on. |
| VBUS, PMID, SYS, BAT, 5V1, GND, EE_WP | Test pads | For service measurements only. |

!!! danger "Battery packs on J3"
    **The board has no reverse-polarity protection. A pack wired backwards damages it.** Check that the pack and any lead are wired + to pad 2 before connecting. With the PinGoblin Battery Pack, use an XT30 lead wired red to + at both ends.

To unplug the pack, pull on the XT30 plug, not the wires.
