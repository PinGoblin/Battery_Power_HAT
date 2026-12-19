# Software

The `power_hat` library and the `power-hat` service run on the Raspberry Pi. See [Installation](installation.md) to install them, and the [2S Battery Power HAT+ API](../api/index.md) for the library reference.

## Service functions

- Reads the charger every 2 s: Battery voltage and current, input voltage and current, system voltage and charger status.
- Configures the charger at start-up: Charge voltage 8.2 V, charge current for the pack, input current limit for the adapter, and SW1 wake-up.
- Estimates the remaining charge, and recalibrates the estimate at every full charge.
- Records faults in the system journal (see [Fault codes](../api/faults.md)).
- On battery, shuts the Pi down at 5 % charge, or sooner if the battery voltage under load falls to 6.2 V.
- Switches the board off (ship mode) after a shutdown on battery.

## Commands

| Command | Description |
| --- | --- |
| `power-hat status` | Prints a report: Readings, charge, adapter and faults. |
| `power-hat watch` | Live report, refreshed every 2 s. Press Ctrl+C to stop. |
| `power-hat faults` | Lists every fault code and what to do about it. |
| `systemctl status power-hat` | Shows whether the service is running. |
| `journalctl -u power-hat -f` | Shows faults and events as they happen. |
| `sudo power-hat install --pack dual --cell-mah 3000` | Installs the service, or changes the pack settings. |
| `sudo power-hat uninstall` | Removes the service and the shutdown hook. |

To update or remove the software, see [Installation](installation.md#changing-updating-and-removing-the-software).

## Custom programs

For a program that responds to power loss, start from the [Complete example: Power logger](../api/guide/example.md).

## Charger settings

The charger keeps the service's settings while the service is stopped. It returns to its defaults (8.4 V, 1 A) when the pack is disconnected, until the service runs again.
