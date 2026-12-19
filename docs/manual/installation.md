# Installation

You need Raspberry Pi OS Bookworm or later, an internet connection, and a USB-C PD adapter that offers 9 V or 15 V at 3 A (see [Power sources](power-sources.md)).

**Minimum connections:** The PinGoblin 2S Battery Power HAT+ on the Pi's 40-pin header, a battery pack on J3 (PinGoblin Battery Pack: through an XT30 male-to-female lead, 18 AWG or thicker), and the USB-C adapter in J1.

| Connection | Status |
| --- | --- |
| 40-pin header to the Raspberry Pi | **(Required)** |
| J3: Battery pack, XT30 (see [Battery requirements](battery.md)) | **(Required)** for battery backup |
| XT30 male-to-female lead (18 AWG or thicker), PinGoblin Battery Pack to J3 | **(Required)** with the PinGoblin Battery Pack |
| J1: USB-C PD adapter | **(Required)** for the first start and for charging |

## 1. Connect power

1. Switch the battery pack on, if it has a switch, and connect it to J3. PinGoblin Battery Pack: Plug the male end of the XT30 male-to-female lead (18 AWG or thicker) into the pack and the female end into J3.
2. Connect the USB-C adapter to J1. The Pi starts.

!!! info "The Pi's own USB-C port"
    The Pi does not need its own supply. If one is connected, the board blocks current from it.

## 2. Enable I²C

Run `sudo raspi-config`, choose **Interface Options → I2C** and select **Yes**.

## 3. Install the software

```bash
sudo apt update
sudo apt install -y git python3-pip
sudo pip install --break-system-packages git+https://github.com/PinGoblin/Battery_Power_HAT
```

## 4. Install the service

The service shuts the Pi down at 5 % charge, then switches the board off. Replace `3000` with the capacity of one cell (mAh):

=== "2 cells (2S1P), such as the PinGoblin Battery Pack DUAL"

    ```bash
    sudo power-hat install --pack dual --cell-mah 3000
    ```

=== "4 cells (2S2P), such as the PinGoblin Battery Pack QUAD"

    ```bash
    sudo power-hat install --pack quad --cell-mah 3000
    ```

For other packs, use `--pack quad` for 4 cells or more.

## 5. USB current limit (Raspberry Pi 5 only)

1. Add `usb_max_current_enable=1` to the end of `/boot/firmware/config.txt`.
2. Run `sudo rpi-eeprom-config --edit` and add `PSU_MAX_CURRENT=5000`.

## 6. Restart and verify

```bash
sudo reboot
```

| Command | Expected result |
| --- | --- |
| `power-hat status` | A report with the battery voltage and charge, and `Faults : none` |
| `systemctl status power-hat` | `active (running)` |

If either check fails, see [Troubleshooting](troubleshooting.md).

## Changing, updating and removing the software

| Task | Command |
| --- | --- |
| Change the pack type or cell capacity | `sudo power-hat install --pack quad --cell-mah 3500` |
| Update the software | `sudo pip install --break-system-packages --force-reinstall --no-deps git+https://github.com/PinGoblin/Battery_Power_HAT`, then `sudo power-hat install` |
| Remove the software | `sudo power-hat uninstall`, then `sudo pip uninstall --break-system-packages power-hat` |

## Example program

Save this as `power_example.py` and run it with `python3 power_example.py`:

```python
from power_hat import Power, PowerError

try:
    hat = Power(cells_parallel=1, cell_capacity_mah=3000)   # cells_parallel=2 for a QUAD pack
    s = hat.poll()
except (PowerError, OSError) as e:
    raise SystemExit("2S Battery Power HAT+ not available: %s" % e)

print(s.vbat, s.ibat, s.soc, s.on_battery)
print(s.fault_codes())
print(hat.report(s))
```

The program prints the battery voltage (V), battery current (A), charge (%), the power source, the fault codes and a full report. See the [2S Battery Power HAT+ API](../api/index.md) for every reading, and the [Complete example](../api/guide/example.md) for a program that logs readings and responds to power loss.
