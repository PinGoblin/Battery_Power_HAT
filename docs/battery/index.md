# PinGoblin Battery Pack Library

The `pingoblin_battery` library reads the I²C monitor on the PinGoblin Battery Pack DUAL and QUAD (Ver 1.3 and later) and works out the pack's state of charge, time to empty and time to full. The same code runs on a Raspberry Pi (Python 3.7 or later) and on MicroPython boards such as the Raspberry Pi Pico and ESP32. It needs no third-party packages.

A pack with a monitor works on its own, with any of these hosts: It does not need the PinGoblin 2S Battery Power HAT+. With the HAT, the [`power_hat`](../api/index.md) library can read the pack's monitor too: See [Using the pack monitor with the HAT](#using-the-pack-monitor-with-the-hat).

!!! note "Pack version"
    The monitor is on packs marked Ver 1.3 or later on the underside. Earlier packs have no I²C connection.

## What the monitor measures

| Reading | Range and resolution | Notes |
|---|---|---|
| Cell voltage (both cells together) | 0–36 V, 1.25 mV | Measured before the pack's fuse |
| Current | ±16 A, 0.5 mA | Positive while charging, negative while discharging |
| Power | Worked out from the two | Positive while the pack supplies power |

The library works out the state of charge by counting the charge in and out, starting from the cell voltage. It sets 100 % when the voltage reaches the charge voltage and the charge current has dropped below one-twentieth of the capacity. It cannot read each cell on its own.

!!! warning "Readings with the pack off"
    The readings are only valid while the pack's switch is ON and no cut-off has operated. With the switch OFF or a cut-off tripped, the pack's negative side is disconnected from the cells, and the monitor's readings mean nothing.

## Wiring

The 4-pin header on the pack has 2.54 mm pins. Pin 1 has the square pad.

| Pack pin | Signal | Raspberry Pi pin | MicroPython board |
|---|---|---|---|
| 1 | GND | 6 (GND) | GND |
| 2 | VCC | 1 (3.3 V) | 3.3 V, or 5 V on a 5 V board |
| 3 | SDA | 3 (GPIO 2, SDA) | I²C SDA |
| 4 | SCL | 5 (GPIO 3, SCL) | I²C SCL |

!!! warning "VCC sets the I²C voltage"
    The pack's SDA and SCL pull-ups go to VCC. On a Raspberry Pi, connect VCC to 3.3 V (pin 1), never to 5 V: 5 V on SDA and SCL can damage the Pi.

On a Pi fitted with the PinGoblin 2S Battery Power HAT+, use the header pins that come through the top of the HAT. The monitor shares the bus with the HAT's chips (0x28 and 0x6B).

## Address

Two switches on the underside of the pack set the address. Up to four packs can share one I²C bus.

| Switch 1 | Switch 2 | Address |
|---|---|---|
| OFF | OFF | 0x41 (as supplied) |
| ON | OFF | 0x40 |
| OFF | ON | 0x45 |
| ON | ON | 0x44 |

Some other chips use these addresses: 0x40 (Si7021, HTU21D, PCA9685) and 0x44/0x45 (SHT3x, SHT4x). The library checks the chip's ID, so it never mistakes such a chip for a pack, but two chips at one address cannot work: Set the pack to a free address.

!!! note "Packs in series"
    Packs connected in series through the PinGoblin 2S to 6S Battery Pack Series Adapter cannot share an I²C bus, because each pack's ground is at a different voltage. Read packs one at a time, or only when they are not connected in series.

## Quick start

```python
from pingoblin_battery import Pack, PowerError

try:
    pack = Pack(pack="dual", cell_capacity_mah=3000)        # Raspberry Pi, address 0x41
except (PowerError, OSError) as e:
    raise SystemExit("Pack monitor not available: %s" % e)

s = pack.poll()
print(s.voltage, s.current, s.soc, s.time_to_empty_h)
```

Call `poll()` every 1–5 s so that the charge count keeps up. To keep the learned capacity between runs, pass `state_file="/var/lib/pingoblin-battery/pack.json"`.

On MicroPython, pass your board's I²C object:

```python
from machine import I2C, Pin
from pingoblin_battery import Pack

pack = Pack(I2C(0, sda=Pin(4), scl=Pin(5), freq=400000), pack="quad")
print(pack.poll())
```

Several packs:

```python
from pingoblin_battery import LinuxI2C, Pack, find_packs

i2c = LinuxI2C(1)
packs = [Pack(i2c, a, pack="dual") for a in find_packs(i2c)]
for p in packs:
    print(p.poll())
```

## Using the pack monitor with the HAT

Pass `pack_monitor` to [`Power`][power_hat.board.Power]: `True` uses the first pack found, or give its address. For the service, run `sudo power-hat install --pack-monitor auto`.

```python
from power_hat import Power

hat = Power(cells_parallel=1, pack_monitor=True)
s = hat.poll()
print(s.pack_voltage, s.pack_current, s.lead_resistance)
```

With the monitor, the HAT library adds:

| Fault | When |
|---|---|
| `PACK_OUTPUT_OPEN` | The pack reports charged cells, but no battery voltage reaches the HAT: an unplugged or broken XT30 lead, or a blown pack fuse. It replaces `BAT_ABSENT` in this case. |
| `PACK_LEAD_RESISTANCE_HIGH` | The resistance between the cells and the HAT (pack fuse, XT30 lead and plugs) stays above 80 mΩ while 1 A or more flows. |
| `BUS_PACK_MISSING` | The monitor has not answered for 10 s. Power is not affected. |

The state of charge still comes from the HAT's charger, which also knows when charging has finished.

## Contents

- [Installation](install.md): Raspberry Pi OS or MicroPython.
- API reference: [Pack](reference/pack.md), [INA226 driver](reference/ina226.md), [Pack ratings](reference/packs.md), [Battery model](reference/monitor.md), [I²C bus and errors](reference/bus.md), [Command-line tool](reference/cli.md).
