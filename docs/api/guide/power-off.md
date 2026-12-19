# Power-off integration (Raspberry Pi OS)

The `power-hat` service shuts the Pi down cleanly at low battery. The shutdown hook then turns the PinGoblin 2S Battery Power HAT+ off, so the battery pack is not drained while the Pi is halted. Both are part of the library.

## Install

1. [Install the library](install.md).
2. Install and start the service and the hook. Give your pack type (`dual` or `quad`) and the rated capacity of one cell:

    ```sh
    sudo power-hat install --pack dual --cell-mah 3000
    ```

The command writes three files, then enables and starts the service:

| File | What it is |
|---|---|
| `/etc/default/power-hat` | Settings: `POWER_HAT_CELLS_PARALLEL`, `POWER_HAT_CELL_MAH`, `POWER_HAT_LOW_SOC`. Read by the service and the hook. |
| `/etc/systemd/system/power-hat.service` | The service. It runs `python3 -m power_hat.cli service`. |
| `/usr/lib/systemd/system-shutdown/power-hat-shutdown` | The shutdown hook. |

Run the command again to change the settings: Options you leave out keep their current values. After editing `/etc/default/power-hat` by hand, run `sudo systemctl restart power-hat`. `sudo power-hat uninstall` removes all three files.

## The service

`power-hat service`:

- Polls every 2 s and logs every fault to the journal (`journalctl -u power-hat`).
- Writes the latest status to `/run/power-hat/status.json` for other programs.
- At low battery, creates `/run/power-hat-lowbatt` and runs `systemctl poweroff`.

`examples/pi_daemon.py` in the repository is the same loop as a standalone script, as a starting point for your own monitoring program.

## The shutdown hook

The hook runs as the last step of a power-off or halt. It never acts on a reboot. It calls [`power_off()`][power_hat.board.Power.power_off], which does one of three things:

| Situation | Action |
|---|---|
| No adapter | Ship mode. The board turns off. Press SW1 or plug in an adapter to start again. |
| Adapter connected, low-battery shutdown | System reset, so the Pi starts again on mains power instead of staying halted. |
| Adapter connected, shutdown by the user | Nothing. The Pi halts and the board stays on. |
