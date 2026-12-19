# power_hat: PinGoblin 2S Battery Power HAT+ library for Python and MicroPython

`power_hat` reads and controls everything the PinGoblin 2S Battery Power HAT+ can measure, control or report. The same code runs on a Raspberry Pi (Python 3.7 or later) and on MicroPython boards. It needs no third-party packages.

**Documentation:** <https://pingoblin.github.io/Battery_Power_HAT/>

- **2S Battery Power HAT+ User Manual** (`docs/manual/`): Setting up and using the board and the battery pack.
- **2S Battery Power HAT+ API** (`docs/api/`): Installation, concepts, power-off integration, fault codes and the full API reference.

The files in `docs/` are the master copy of both. CI builds and publishes the site on every push to `main`.

## Installation

### Raspberry Pi

1. Enable I²C: Run `sudo raspi-config` and choose **Interface Options → I2C**.
2. Install the library and check that it can see the board:

    ```sh
    sudo pip install --break-system-packages git+https://github.com/PinGoblin/Battery_Power_HAT
    power-hat status
    ```

3. Install the service that shuts the Pi down at low battery (`dual` or `quad` pack, and the capacity of one cell):

    ```sh
    sudo power-hat install --pack dual --cell-mah 3000
    ```

### MicroPython

Download `power_hat-mpy-<version>.zip` from the [latest release](https://github.com/PinGoblin/Battery_Power_HAT/releases/latest), unzip it and copy the folder to the board:

```sh
mpremote cp -r power_hat :
```

See [Installation](https://pingoblin.github.io/Battery_Power_HAT/api/guide/install/) for the full steps.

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

## Examples

| Script | What it does |
|---|---|
| `examples/pi_status.py` | Prints the status once. |
| `examples/pi_daemon.py` | A standalone version of the `power-hat service` loop, as a starting point for your own program. |
| `examples/power_logger.py` | A complete application: logs to CSV, reports faults and power cuts, and shuts down at low battery. |
| `examples/micropython_main.py` | MicroPython: prints the battery state every 2 s. |

Every example runs without hardware with `--mock`, from a copy of this repository:

```sh
PYTHONPATH=. python3 examples/pi_status.py --mock
```

## Contributing

Testing, CI, releases and the generated fault codes page: See [CONTRIBUTING.md](CONTRIBUTING.md).

## Version 2.0.0

The product is now the PinGoblin 2S Battery Power HAT+ (it was the UPS HAT+), and the library is renamed to match. Nothing is carried over under the old names:

| 1.x | 2.0.0 |
|---|---|
| Package `ups-hat`, `import ups_hat` | Package `power-hat`, `import power_hat` |
| `UPS`, `UPSError` | `Power`, `PowerError` |
| Command `ups-hat`, service `ups-hat.service`, shutdown hook `ups-hat-shutdown` | `power-hat`, `power-hat.service`, `power-hat-shutdown` |
| `/etc/default/ups-hat`, `/var/lib/ups-hat`, `/var/log/ups-hat`, `/run/ups-hat` | the same paths with `power-hat` |
| Environment variables `UPS_HAT_*` | `POWER_HAT_*` |
| Repository `PinGoblin/UPS_HAT`, docs at `pingoblin.github.io/UPS_HAT/` | `PinGoblin/Battery_Power_HAT`, `pingoblin.github.io/Battery_Power_HAT/` |

To move a 1.x install: `sudo ups-hat uninstall` (or stop and disable `ups-hat.service`), `sudo pip uninstall --break-system-packages ups-hat`, then install from the new repository (see Installation above) and run `sudo power-hat install`.

## Version 1.5.0

`sudo ups-hat install` installs the monitoring service and the shutdown hook, with the settings in `/etc/default/ups-hat`. The `examples/systemd` files are gone: They were not installed by pip, so the old copy commands only worked from a clone of the repository.

## Version 1.4.1

A short press of SW1 now wakes the board from ship mode, as the manual describes. Before 1.4.1, SW1 had to be held for 1 s.

## Version 1.4.0

The main class is `UPS` and the base error class is `UPSError`. Code written for 1.3 needs those two names changed; nothing else in the interface changed.

## Licence

MIT. See [LICENSE](LICENSE).
