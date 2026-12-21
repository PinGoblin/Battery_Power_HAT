# PinGoblin 2S Battery Power HAT+ Library

The `power_hat` library reads and controls everything the PinGoblin 2S Battery Power HAT+ can measure, control or report. The same code runs on a Raspberry Pi (Python 3.7 or later) and on MicroPython boards such as the Raspberry Pi Pico and ESP32. It needs no third-party packages.

The library talks to two chips on the PinGoblin 2S Battery Power HAT+ I²C bus:

| Chip | Function | Address |
|---|---|---|
| BQ25798 | Charger, power path, measurements, ship mode | 0x6B |
| STUSB4500 | USB-C PD controller | 0x28 |

The 5.1 V output stage has no I²C connection, and nor do batteries other than the PinGoblin packs. The library works out their state from the charger's measurements and reports their faults with the source `inferred`. The PinGoblin Battery Pack DUAL and QUAD have their own I²C monitor: Pass `pack_monitor=True` to read it as well (see [Battery Pack API](../battery/index.md#using-the-pack-monitor-with-the-hat)).

The battery model, the I²C layer and the exception classes come from the battery library, [`pingoblin_battery`](../battery/index.md), which is installed with this one.

!!! warning "USB-C adapter"
    Use a USB PD adapter that offers 9 V or 15 V at 3 A. A 5 V-only adapter is not supported: The library reports `PD_NO_CONTRACT` or `PD_LOW_CONTRACT`.

## Quick start

```python
from power_hat import Power, PowerError

try:
    hat = Power(cells_parallel=1, cell_capacity_mah=3000)   # Raspberry Pi
    s = hat.poll()
except (PowerError, OSError) as e:
    raise SystemExit("2S Battery Power HAT+ not available: %s" % e)

print(s.vbat, s.ibat, s.soc, s.on_battery)
print(s.fault_codes())
print(hat.report(s))
```

To act on faults as they happen:

```python
@hat.on_fault
def alert(fault):
    print(fault)            # [WARNING] BAT_HIGH_RESISTANCE: Battery path resistance is high. (ohm=0.41)

hat.run(interval_s=2)       # poll forever
```

## Contents

- [Installation](guide/install.md): Raspberry Pi OS or MicroPython.
- [Concepts](guide/concepts.md): Polling, units, state of charge and the settings the library enforces.
- [Power-off integration](guide/power-off.md): The service and shutdown hook that shut the Pi down at low battery.
- [Complete example: Power logger](guide/example.md): A full application to start your own project from.
- [Safety and limits](guide/safety.md): Limits the library enforces, and calls that can cause damage.
- [Fault codes](faults.md): Every fault, its meaning and what to do.
- [API reference](reference/power.md): Every class, method and property.
- [Glossary](glossary.md)
