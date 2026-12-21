# pingoblin-battery

Python and MicroPython library for the PinGoblin Battery Pack DUAL and QUAD.

- Reads the pack's I²C monitor (pack Ver 1.3 and later): cell voltage, current and power.
- Works out state of charge, time to empty and time to full, and learns the cells' capacity.
- Runs on a Raspberry Pi with no extra packages, and on MicroPython boards (Pico, ESP32).

The PinGoblin 2S Battery Power HAT+ library (`power_hat`) is built on this one, and
installing it installs this library too.

## Install

Raspberry Pi, this library only:

```sh
sudo pip install --break-system-packages "git+https://github.com/PinGoblin/Battery_Power_HAT#subdirectory=battery"
```

MicroPython:

```sh
mpremote mip install github:PinGoblin/Battery_Power_HAT/battery/micropython
```

## Use

```python
from pingoblin_battery import Pack

pack = Pack(pack="quad", cell_capacity_mah=3000)
print(pack.poll())
```

Or from the command line: `pingoblin-battery status`.

Documentation: https://pingoblin.github.io/Battery_Power_HAT/battery/
