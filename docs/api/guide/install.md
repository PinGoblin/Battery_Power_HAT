# Installation

## Raspberry Pi

1. Enable I²C: Run `sudo raspi-config` and choose **Interface Options → I2C**, or add `dtparam=i2c_arm=on` to `/boot/firmware/config.txt` and reboot.
2. Give your user access to I²C, then log out and back in:

    ```sh
    sudo usermod -aG i2c $USER
    ```

3. Install the library:

    ```sh
    sudo pip install --break-system-packages git+https://github.com/PinGoblin/Battery_Power_HAT
    ```

    To install a particular release, add its tag: `git+https://github.com/PinGoblin/Battery_Power_HAT@v1.4.0`.

    This also installs the battery library, `pingoblin_battery`, and its `pingoblin-battery` command.

4. Check that the library can see the PinGoblin 2S Battery Power HAT+:

    ```sh
    power-hat status
    ```

## MicroPython

Connect the PinGoblin 2S Battery Power HAT+ header I²C pins to the board: Pin 3 (SDA), pin 5 (SCL) and pin 6 (GND).

=== "Precompiled files (recommended)"

    1. Download `power_hat-mpy-<version>.zip` from the [latest release](https://github.com/PinGoblin/Battery_Power_HAT/releases/latest) and unzip it.
    2. Check that the `.mpy` version in `README.txt` in the zip matches your MicroPython firmware.
    3. Copy the folder to the board:

        ```sh
        mpremote cp -r power_hat :
        mpremote cp -r pingoblin_battery :
        ```

        From 2.1.0, `power_hat` needs the `pingoblin_battery` folder from the same zip.

    The board loads these files without compiling them, so they need the least RAM.

=== "Source files"

    Install the `.py` files from GitHub into `/lib` on the board:

    ```sh
    mpremote mip install github:PinGoblin/Battery_Power_HAT/micropython            # latest
    mpremote mip install github:PinGoblin/Battery_Power_HAT/micropython@v1.4.0     # a release
    ```

    The board compiles these files when you import them, which needs more RAM: See [MicroPython notes](micropython.md).

Then create a `Power` with your board's I²C pins, for example on a Raspberry Pi Pico:

```python
from machine import I2C, Pin
from power_hat import Power

hat = Power(I2C(0, sda=Pin(4), scl=Pin(5), freq=400000), pi_monitor=False)
print(hat.report())
```

## Command-line tool

Raspberry Pi only.

| Command | Description |
|---|---|
| `power-hat status` | One-off report (the default). |
| `power-hat watch [secs]` | Live report, refreshed every `secs` seconds (default 2). |
| `power-hat json` | One snapshot as JSON. |
| `power-hat faults` | List every fault code. |
| `power-hat registers` | Dump the charger registers. |
| `power-hat pd` | USB-C PD configuration and contract. |
| `power-hat poweroff [low]` | Shutdown hook: Ship mode, reset or nothing. |
| `sudo power-hat install [--pack dual\|quad] [--cell-mah N] [--pack-monitor off\|auto\|0x41]` | Install and start the service and the shutdown hook: See [Power-off integration](power-off.md). |
| `sudo power-hat uninstall` | Remove the service, the hook and the settings file. |
| `power-hat service` | The monitoring loop that the service runs. |

| Environment variable | Default | Meaning |
|---|---|---|
| `POWER_HAT_CELLS_PARALLEL` | `1` | `1` for a DUAL pack (2 cells), `2` for a QUAD pack (4 cells). |
| `POWER_HAT_CELL_MAH` | `3000` | Rated capacity of one cell. |
| `POWER_HAT_LOW_SOC` | `5` | The service shuts the Pi down at this state of charge (%). |
| `POWER_HAT_STATE` | `/var/lib/power-hat/state.json` | File for learned battery data. |
| `POWER_HAT_PACK_MONITOR` | `off` | Read the pack's own I²C monitor (pack Ver 1.3 and later): `off`, `auto` or an address such as `0x41`. |
