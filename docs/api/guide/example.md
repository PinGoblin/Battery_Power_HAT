# Complete example: Power logger

`examples/power_logger.py` is a complete application built on the library. Use it as the starting point for your own project. It does everything a program that depends on the PinGoblin 2S Battery Power HAT+ needs:

| Part | Description |
|---|---|
| 1. Open the board | Creates a [`Power`][power_hat.board.Power] and reports a clear message if I²C, the board or a setting is wrong. |
| 2. React to faults | Prints every fault when it appears and when it clears, through [`on_fault`][power_hat.board.Power.on_fault] and [`on_clear`][power_hat.board.Power.on_clear]. |
| 3. Log | Writes the battery and power readings to a CSV file every 10 s. |
| 4. Poll and act | Reports mains loss and return, and shuts the Pi down cleanly when [`should_shutdown`][power_hat.board.Snapshot] is set. The shutdown hook then switches the board off. |

## Simulation

From a copy of the repository:

```sh
git clone https://github.com/PinGoblin/Battery_Power_HAT
cd Battery_Power_HAT
PYTHONPATH=. python3 examples/power_logger.py --mock
```

`--mock` runs a simulated board through a scripted power cut: Three readings on mains, then three on the pack, then a nearly flat pack.

```
21:55:09 Logging to /tmp/power-logger-uzdwpeg2/power.csv every 0 s
21:55:09 Mains lost: running on the pack (72 % charge, 1.3 h left)
21:55:09 FAULT   [CRITICAL] BAT_CRITICAL: Battery critically low: Shut down now. (soc=72.2, vbat=6.1)
21:55:09 Battery low (6.10 V): shutting down
21:55:09 (--mock: not shutting down)
21:55:09 Log written to /tmp/power-logger-uzdwpeg2/power.csv
```

## Installation on the Raspberry Pi

The logger replaces the `power-hat` service: Two programs that both shut the Pi down would each act on low battery. It keeps the shutdown hook that `sudo power-hat install` installed.

1. [Install the library](install.md) and the service with `sudo power-hat install --pack dual --cell-mah 3000`. This also installs the shutdown hook.
2. Stop the `power-hat` service. The shutdown hook stays installed:

    ```sh
    sudo systemctl disable --now power-hat
    ```

3. Download the logger and run it once to check it:

    ```sh
    curl -O https://raw.githubusercontent.com/PinGoblin/Battery_Power_HAT/main/examples/power_logger.py
    sudo python3 power_logger.py --pack dual --cell-mah 3000 --no-shutdown
    ```

    Unplug the USB-C adapter: The logger prints `Mains lost`. Plug it back in, then press Ctrl+C.

4. Install it as a service, so it starts at every boot. Create `/etc/systemd/system/power-logger.service`:

    ```ini
    [Unit]
    Description=PinGoblin 2S Battery Power HAT+ power logger
    After=local-fs.target

    [Service]
    ExecStart=/usr/bin/python3 /usr/local/bin/power_logger.py --pack dual --cell-mah 3000
    Restart=always
    RestartSec=5

    [Install]
    WantedBy=multi-user.target
    ```

    Then:

    ```sh
    sudo install -m 755 power_logger.py /usr/local/bin/
    sudo systemctl daemon-reload
    sudo systemctl enable --now power-logger
    journalctl -u power-logger -f
    ```

The readings are in `/var/log/power-hat/power.csv`. To go back to the standard service: `sudo systemctl disable --now power-logger` and `sudo systemctl enable --now power-hat`.

## Source code

```python
--8<-- "examples/power_logger.py"
```

## Description

**1. Open the board.** `Power()` opens `/dev/i2c-1` and applies the board settings: The charge voltage and current for the pack, the measurement ADC, and the short SW1 wake-up. It raises `ValueError` for a wrong setting, `OSError` when I²C is not enabled, and [`PowerError`][pingoblin_battery.bus.PowerError] for a board problem. The message of each says what to do.

**2. React to faults.** The callbacks run inside `poll()`, once when a fault appears and once when it clears. A fault never repeats while it lasts, so a callback can send an email or a notification without flooding.

**3. Log.** `poll()` returns a [`Snapshot`][power_hat.board.Snapshot]. Every field is in volts, amps, watts, % or hours (see [Concepts](concepts.md#units)). `soc` and `time_to_empty_h` are `None` until the battery model has enough data.

**4. Poll and act.** `on_battery` changes the moment mains is lost or returns. `should_shutdown` is set at 5 % charge, or at 6.2 V under load, whichever comes first. The logger then writes `/run/power-hat-lowbatt` and runs `systemctl poweroff`. At the end of the shutdown, the hook sees the flag. On battery, it switches the board off. If mains has returned, it power-cycles the Pi instead, so the Pi starts again.

## Modification

| Task | Change |
|---|---|
| Save your own program's work before the Pi shuts down | Do it where the logger prints `Battery low`, before `systemctl poweroff`. |
| Close your program gracefully on mains loss | Act where it prints `Mains lost`; `s.time_to_empty_h` says how long is left. |
| Shut down earlier | Pass `low_battery_soc=20` to `Power()`. |
| Send an alert on a fault | Replace the `on_fault` callback. `f.severity`, `f.code` and `f.advice` say what happened and what to do. |
