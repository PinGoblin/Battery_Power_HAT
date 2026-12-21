# Installation

The PinGoblin 2S Battery Power HAT+ library installs this library too. Install it on its own only for a pack without the HAT.

## Raspberry Pi

1. Enable I²C: Run `sudo raspi-config` and choose **Interface Options → I2C**, then reboot.
2. Give your user access to I²C, then log out and back in:

    ```sh
    sudo usermod -aG i2c $USER
    ```

3. Install the library:

    ```sh
    sudo pip install --break-system-packages "git+https://github.com/PinGoblin/Battery_Power_HAT#subdirectory=battery"
    ```

4. Check that the library can see the pack:

    ```sh
    pingoblin-battery scan
    pingoblin-battery status --pack dual --cell-mah 3000
    ```

Install either this library or the PinGoblin 2S Battery Power HAT+ library (`power-hat`), not both: `power-hat` already includes it.

## MicroPython

=== "Precompiled files (recommended)"

    1. Download `pingoblin_battery-mpy-<version>.zip` from the [latest release](https://github.com/PinGoblin/Battery_Power_HAT/releases/latest) and unzip it.
    2. Check that the `.mpy` version in `README.txt` in the zip matches your MicroPython firmware.
    3. Copy the folder to the board:

        ```sh
        mpremote cp -r pingoblin_battery :
        ```

=== "Source files"

    ```sh
    mpremote mip install github:PinGoblin/Battery_Power_HAT/battery/micropython
    ```

## Command-line tool

Raspberry Pi and other Linux computers.

| Command | Description |
|---|---|
| `pingoblin-battery scan` | List the addresses where a pack monitor answers. |
| `pingoblin-battery status` | One reading of each pack (the default). |
| `pingoblin-battery watch [secs]` | Readings refreshed every `secs` seconds (default 2). |
| `pingoblin-battery json` | One reading of each pack as JSON. |

| Option | Default | Meaning |
|---|---|---|
| `--address A` | every pack found | Monitor address, for example `0x41`. |
| `--pack P` | `dual` | `dual` (2 cells) or `quad` (4 cells). |
| `--cell-mah N` | `3000` | Rated capacity of one cell. |
| `--bus N` | `1` | Linux I²C bus number. |

The first reading's state of charge is estimated from the voltage. It is most accurate after the pack has rested, and `watch` refines it as it runs.
