"""Command-line tool (Raspberry Pi, CPython).

Installed as `power-hat`; also runs as `python3 -m power_hat.cli`.

| Command | What it does |
|---|---|
| `status` | One-off report (the default). |
| `watch [secs]` | Live report, refreshed every `secs` seconds (default 2). |
| `json` | One snapshot as JSON. |
| `faults` | List every fault code the library can report. |
| `registers` | Dump the charger registers. |
| `pd` | USB-C PD configuration and contract. |
| `poweroff [low]` | systemd-shutdown hook: ship mode, reset or nothing. |
| `install [--pack P] [--cell-mah N] [--pack-monitor M]` | Install and start the monitoring service and the shutdown hook (run with `sudo`). `P` is `dual` (2 cells) or `quad` (4 cells). `M` is `off`, `auto` or an address such as `0x41`. |
| `uninstall` | Stop and remove the service, the shutdown hook and the settings file (run with `sudo`). |
| `service` | The monitoring loop that the `power-hat` service runs. |

Environment variables (the service reads them from `/etc/default/power-hat`):

| Variable | Default | Meaning |
|---|---|---|
| `POWER_HAT_CELLS_PARALLEL` | `1` | 1 = DUAL pack (2 cells), 2 = QUAD pack (4 cells). |
| `POWER_HAT_CELL_MAH` | `3000` | Rated capacity of one cell. |
| `POWER_HAT_LOW_SOC` | `5` | The service shuts the Pi down at this state of charge (%). |
| `POWER_HAT_PACK_MONITOR` | `off` | Read the pack's own I²C monitor (pack Ver 1.3 and later): `off`, `auto` or an address such as `0x41`. |
| `POWER_HAT_STATE` | `/var/lib/power-hat/state.json` | Learned battery data. |
"""

import sys
import json
import time

DEFAULT_STATE = "/var/lib/power-hat/state.json"

SETTINGS = "etc/default/power-hat"
UNIT = "etc/systemd/system/power-hat.service"
HOOK = "usr/lib/systemd/system-shutdown/power-hat-shutdown"
RUN_DIR = "/run/power-hat"
LOWBATT_FLAG = "/run/power-hat-lowbatt"

_SETTINGS_TEXT = """# PinGoblin 2S Battery Power HAT+ settings, read by the power-hat service and its shutdown hook.
# After editing: sudo systemctl restart power-hat

# 1 = DUAL pack (2 cells), 2 = QUAD pack (4 cells)
POWER_HAT_CELLS_PARALLEL={parallel}

# Rated capacity of one cell (mAh)
POWER_HAT_CELL_MAH={mah}

# Shut the Pi down at this state of charge (%)
POWER_HAT_LOW_SOC={soc}

# Read the pack's own I2C monitor (pack Ver 1.3 and later): off, auto or an address such as 0x41
POWER_HAT_PACK_MONITOR={monitor}
"""

_UNIT_TEXT = """[Unit]
Description=PinGoblin 2S Battery Power HAT+ monitor
After=local-fs.target

[Service]
Type=simple
EnvironmentFile=-/{settings}
ExecStart={python} -m power_hat.cli service
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
"""

_HOOK_TEXT = """#!/bin/sh
# PinGoblin 2S Battery Power HAT+ shutdown hook, installed by 'power-hat install'.
# systemd runs it as the very last step of a shutdown, with the action as $1.
# poweroff/halt: no adapter -> ship mode (board off); adapter and a low-battery
# shutdown -> power-cycle so the Pi starts again on mains. Never acts on reboot.
case "$1" in
  poweroff|halt)
    if [ -r /{settings} ]; then set -a; . /{settings}; set +a; fi
    if [ -e {flag} ]; then
      {python} -m power_hat.cli poweroff low
    else
      {python} -m power_hat.cli poweroff
    fi
    ;;
esac
exit 0
"""


def _hat(args):
    from . import Power
    import os
    state = os.environ.get("POWER_HAT_STATE", DEFAULT_STATE)
    try:
        os.makedirs(os.path.dirname(state), exist_ok=True)
    except OSError:
        state = None
    return Power(cells_parallel=int(os.environ.get("POWER_HAT_CELLS_PARALLEL", "1")),
                  cell_capacity_mah=float(os.environ.get("POWER_HAT_CELL_MAH", "3000")),
                  state_file=state, pack_monitor=_pack_monitor(os.environ.get("POWER_HAT_PACK_MONITOR")))


def _pack_monitor(value):
    """`off`/`auto`/address text to the Power(pack_monitor=...) value; ValueError if it is none of these."""
    v = (value or "off").strip().lower()
    if v in ("off", "no", "0", ""):
        return None
    if v in ("auto", "on", "yes"):
        return True
    a = int(v, 16 if v.startswith("0x") else 10)
    if not 0x08 <= a <= 0x77:
        raise ValueError(value)
    return a


def _option(argv, name, default):
    if name in argv:
        i = argv.index(name)
        if i + 1 < len(argv):
            return argv[i + 1]
    return default


def _read_settings(path):
    out = {}
    try:
        with open(path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    out[k.strip()] = v.strip()
    except OSError:
        pass
    return out


def _systemctl(*args):
    import subprocess
    return subprocess.call(["systemctl"] + list(args))


def _install(argv, root="/", systemctl=None):
    """Write the settings file, the service and the shutdown hook, then start the service."""
    import os
    if systemctl is None:
        systemctl = _systemctl
    if root == "/" and hasattr(os, "geteuid") and os.geteuid() != 0:
        print("Run it with sudo: sudo power-hat install")
        return 1
    settings = os.path.join(root, SETTINGS)
    old = _read_settings(settings)
    pack = _option(argv, "--pack", None)
    if pack not in (None, "dual", "quad"):
        print("--pack must be dual (2 cells) or quad (4 cells), not %r" % pack)
        return 2
    parallel = {"dual": "1", "quad": "2"}.get(pack, old.get("POWER_HAT_CELLS_PARALLEL", "1"))
    mah = _option(argv, "--cell-mah", old.get("POWER_HAT_CELL_MAH", "3000"))
    try:
        mah = str(int(float(mah)))
    except ValueError:
        print("--cell-mah must be a number, for example 3000, not %r" % mah)
        return 2
    soc = old.get("POWER_HAT_LOW_SOC", "5")
    monitor = _option(argv, "--pack-monitor", old.get("POWER_HAT_PACK_MONITOR", "off"))
    try:
        _pack_monitor(monitor)
    except ValueError:
        print("--pack-monitor must be off, auto or an address such as 0x41, not %r" % monitor)
        return 2
    python = sys.executable or "/usr/bin/python3"
    files = ((settings, _SETTINGS_TEXT.format(parallel=parallel, mah=mah, soc=soc, monitor=monitor), 0o644),
             (os.path.join(root, UNIT), _UNIT_TEXT.format(settings=SETTINGS, python=python), 0o644),
             (os.path.join(root, HOOK), _HOOK_TEXT.format(settings=SETTINGS, python=python, flag=LOWBATT_FLAG), 0o755))
    for path, text, mode in files:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)
        os.chmod(path, mode)
        print("wrote", path)
    if root == "/" and not os.path.exists("/dev/i2c-1"):
        print("Note: I2C is not enabled yet. Run sudo raspi-config (Interface Options, I2C), then reboot.")
    systemctl("daemon-reload")
    systemctl("enable", "power-hat")
    systemctl("restart", "power-hat")
    print("power-hat service installed and started for a %s pack, %s mAh cells."
          % ("QUAD" if parallel == "2" else "DUAL", mah))
    print("Check it with: systemctl status power-hat")
    return 0


def _uninstall(root="/", systemctl=None):
    """Stop and remove the service, the shutdown hook and the settings file."""
    import os
    if systemctl is None:
        systemctl = _systemctl
    if root == "/" and hasattr(os, "geteuid") and os.geteuid() != 0:
        print("Run it with sudo: sudo power-hat uninstall")
        return 1
    systemctl("disable", "--now", "power-hat")
    for rel in (UNIT, HOOK, SETTINGS):
        path = os.path.join(root, rel)
        try:
            os.remove(path)
            print("removed", path)
        except FileNotFoundError:
            pass
    systemctl("daemon-reload")
    print("power-hat service removed. To remove the library too: sudo pip uninstall --break-system-packages power-hat")
    return 0


def _service_hat():
    from . import Power
    import os
    state = os.environ.get("POWER_HAT_STATE", DEFAULT_STATE)
    try:
        os.makedirs(os.path.dirname(state), exist_ok=True)
    except OSError:
        state = None
    return Power(cells_parallel=int(os.environ.get("POWER_HAT_CELLS_PARALLEL", "1")),
               cell_capacity_mah=float(os.environ.get("POWER_HAT_CELL_MAH", "3000")),
               low_battery_soc=float(os.environ.get("POWER_HAT_LOW_SOC", "5")),
               state_file=state, pack_monitor=_pack_monitor(os.environ.get("POWER_HAT_PACK_MONITOR")))


def _service(hat, run_dir=RUN_DIR, flag=LOWBATT_FLAG, polls=None, period=2.0, poweroff=None):
    """The monitoring loop: log faults, write status.json, shut down at low battery."""
    import os
    import signal
    if poweroff is None:
        poweroff = lambda: _systemctl("poweroff")
    os.makedirs(run_dir, exist_ok=True)

    def log(msg):
        print(msg, flush=True)

    hat.on_fault(lambda f: log("FAULT %s" % f))
    hat.on_clear(lambda f: log("CLEARED %s" % f.code))

    def stop(signum, frame):
        hat.save_state(clean=True)          # systemd stops the service during every shutdown
        log("power-hat service stopped")
        sys.exit(0)

    try:
        signal.signal(signal.SIGTERM, stop)
    except ValueError:                      # not in the main thread (tests)
        pass
    log("power-hat service started")
    shutting_down = False
    on_battery = None
    n = 0
    while polls is None or n < polls:
        s = hat.poll()
        if s.charger_ok and s.on_battery != on_battery:
            if s.on_battery:
                log("Mains lost: running on the battery (%s %% charge)" % ("--" if s.soc is None else "%.0f" % s.soc))
            elif on_battery is not None:
                log("Mains back: running on the adapter")
            on_battery = s.on_battery
        tmp = os.path.join(run_dir, "status.json.tmp")
        with open(tmp, "w") as f:
            json.dump(s.to_dict(), f, default=str)
        os.replace(tmp, os.path.join(run_dir, "status.json"))
        if s.should_shutdown and not shutting_down:
            shutting_down = True
            log("Battery low (%.2f V, %s %%): shutting down" % (s.vbat or 0, s.soc))
            hat.save_state()
            open(flag, "w").close()
            poweroff()
        n += 1
        if polls is None or n < polls:
            time.sleep(period)
    return 0


def main(argv=None):
    """Run one command-line command.

    Args:
        argv: Arguments without the program name. Defaults to `sys.argv[1:]`.

    Returns:
        Exit status: 0 on success, 2 for an unknown command.
    """
    argv = list(sys.argv[1:] if argv is None else argv)
    cmd = argv[0] if argv else "status"
    if cmd == "faults":
        from .faults import CATALOGUE, SEVERITY_NAMES
        for code in sorted(CATALOGUE):
            sev, src, msg, _ = CATALOGUE[code]
            print("{:28s} {:8s} {:9s} {}".format(code, SEVERITY_NAMES[sev], src, msg))
        return 0
    if cmd == "install":
        return _install(argv[1:])
    if cmd == "uninstall":
        return _uninstall()
    if cmd == "service":
        return _service(_service_hat())
    hat = _hat(argv)
    if cmd == "status":
        hat.poll()
        print(hat.report())
    elif cmd == "watch":
        period = float(argv[1]) if len(argv) > 1 else 2.0
        hat.poll()
        while True:
            print("\x1b[2J\x1b[H" + hat.report())
            time.sleep(period)
    elif cmd == "json":
        hat.poll()
        print(json.dumps(hat.poll().to_dict(), indent=2, default=str))
    elif cmd == "registers":
        for a, v in sorted(hat.charger.dump().items()):
            print("0x{:02X}: 0x{:02X}".format(a, v))
    elif cmd == "pd":
        print(json.dumps(hat.pd_config(), indent=2))
        print("contract:", hat.pd.contract)
    elif cmd == "poweroff":
        low = len(argv) > 1 and argv[1] == "low"
        print(hat.power_off(low_battery=low or None))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
