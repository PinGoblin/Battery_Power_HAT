# I²C monitor

The pack measures its own voltage, current and power, and reports them over I²C on the 4-pin header J2. Any I²C host can read it: a Raspberry Pi, with or without the PinGoblin 2S Battery Power HAT+, or a microcontroller such as a Raspberry Pi Pico or ESP32. The monitor is optional: The pack works without it.

| Reading | Range | Notes |
| --- | --- | --- |
| Voltage (both cells together) | 0–36 V, 1.25 mV steps | Measured at the cells, before the fuse F1 |
| Current | ±16 A, 0.5 mA steps | Charge and discharge |
| Power | Worked out from the two | |

The monitor cannot read each cell on its own. For the state of charge and time to empty, use the [`pingoblin_battery` library](../battery/index.md).

!!! warning "Readings with the pack off"
    The readings are valid only while the switch is ON and no cut-off has operated. With the switch OFF or a cut-off tripped, the readings mean nothing.

## Connecting

J2 is on the top of the board at the left-hand edge, between the holders (see [Specifications](specifications.md#board-layout)). Its pins are 2.54 mm apart; pin 1 has the square pad. The pinout is printed beside it.

| J2 pin | Signal | Raspberry Pi pin | Microcontroller |
| --- | --- | --- | --- |
| 1 | GND | 6 (GND) | GND |
| 2 | VCC | 1 (3.3 V) | 3.3 V, or 5 V on a 5 V board |
| 3 | SDA | 3 (GPIO 2, SDA) | I²C SDA |
| 4 | SCL | 5 (GPIO 3, SCL) | I²C SCL |

Use a 4-way female jumper lead. The monitor takes its power from VCC (3.3–5 V, under 1 mA), not from the cells.

!!! warning "VCC sets the I²C voltage"
    The pack's SDA and SCL pull-ups go to VCC. On a Raspberry Pi, connect VCC to 3.3 V (pin 1), never to 5 V: 5 V on SDA and SCL can damage the Pi.

On a Raspberry Pi fitted with the PinGoblin 2S Battery Power HAT+, use the header pins that come through the top of the HAT, and install the HAT software with `--pack-monitor auto` (see [Using the pack monitor with the HAT](../battery/index.md#using-the-pack-monitor-with-the-hat)).

## Address

The two switches SW2 on the underside set the I²C address. Up to four packs can share one I²C bus. Set the switches with the pack switched OFF, using a toothpick or a small screwdriver.

| SW2 switch 1 | SW2 switch 2 | Address |
| --- | --- | --- |
| OFF | OFF | 0x41 (as supplied) |
| ON | OFF | 0x40 |
| OFF | ON | 0x45 |
| ON | ON | 0x44 |

Some other I²C chips use these addresses: 0x40 (Si7021, HTU21D, PCA9685) and 0x44/0x45 (SHT3x, SHT4x). If one of them is on the same bus, choose a free address.

!!! note "Packs in series"
    Packs connected in series through the PinGoblin 2S to 6S Battery Pack Series Adapter cannot share an I²C bus, because each pack's ground is at a different voltage.

## Checking it

On a Raspberry Pi with the library installed (see [Installation](../battery/install.md)):

```sh
pingoblin-battery scan
pingoblin-battery status --pack dual --cell-mah 3000
```

`scan` lists the address of each pack it finds. If it finds none, see [Troubleshooting](troubleshooting.md).
