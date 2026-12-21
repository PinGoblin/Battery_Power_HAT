"""Command-line tool (Raspberry Pi and other Linux computers, CPython).

Installed as `pingoblin-battery`; also runs as `python3 -m pingoblin_battery.cli`.

| Command | What it does |
|---|---|
| `scan` | List the addresses where a pack monitor answers. |
| `status` | One reading of each pack (the default). |
| `watch [secs]` | Readings refreshed every `secs` seconds (default 2). |
| `json` | One reading of each pack as JSON. |

| Option | Default | Meaning |
|---|---|---|
| `--address A` | every pack found | Monitor address, for example `0x41`. |
| `--pack P` | `dual` | `dual` (2 cells) or `quad` (4 cells). |
| `--cell-mah N` | `3000` | Rated capacity of one cell. |
| `--bus N` | `1` | Linux I²C bus number. |

The first reading's state of charge is estimated from the voltage: it is most accurate
after the pack has rested, and `watch` refines it as it runs.
"""

import json
import sys
import time

USAGE = __doc__


def _option(argv, name, default):
    if name in argv:
        i = argv.index(name)
        if i + 1 < len(argv):
            return argv[i + 1]
    return default


def _line(s):
    if not s.ok:
        return "0x%02X  no answer" % s.address
    soc = "--" if s.soc is None else "%3.0f %%" % s.soc
    text = "0x%02X  %5.2f V  (%.3f V/cell)  %+6.3f A  %+6.2f W  %s" % (
        s.address, s.voltage, s.cell_voltage, s.current, s.power, soc)
    if s.time_to_empty_h:
        text += "  %.1f h to empty" % s.time_to_empty_h
    elif s.time_to_full_h:
        text += "  %.1f h to full" % s.time_to_full_h
    return text


def main(argv=None):
    """Run one command-line command.

    Args:
        argv: Arguments without the program name. Defaults to `sys.argv[1:]`.

    Returns:
        Exit status: 0 on success, 1 when no pack answers, 2 for a usage error.
    """
    from .bus import LinuxI2C
    from .pack import Pack, find_packs
    from .packs import PACKS

    argv = list(sys.argv[1:] if argv is None else argv)
    cmd = argv[0] if argv and not argv[0].startswith("--") else "status"
    if cmd not in ("scan", "status", "watch", "json"):
        print(USAGE)
        return 2
    pack = _option(argv, "--pack", "dual")
    if pack not in PACKS:
        print("--pack must be dual (2 cells) or quad (4 cells), not %r" % pack)
        return 2
    try:
        mah = float(_option(argv, "--cell-mah", "3000"))
        bus = int(_option(argv, "--bus", "1"))
        address = _option(argv, "--address", None)
        address = None if address is None else int(address, 0)
    except ValueError:
        print("--cell-mah, --bus and --address must be numbers, for example --address 0x41")
        return 2

    i2c = LinuxI2C(bus)
    addresses = [address] if address is not None else find_packs(i2c)
    if cmd == "scan":
        for a in addresses:
            print("0x%02X" % a)
        if not addresses:
            print("No pack monitor found on I2C bus %d. Check the 4-pin header (GND, VCC, SDA, SCL)." % bus)
        return 0 if addresses else 1
    if not addresses:
        print("No pack monitor found on I2C bus %d. Check the 4-pin header (GND, VCC, SDA, SCL)." % bus)
        return 1
    packs = [Pack(i2c, a, pack=pack, cell_capacity_mah=mah, required=False) for a in addresses]
    if cmd == "json":
        print(json.dumps([p.poll().to_dict() for p in packs], indent=2))
    elif cmd == "status":
        for p in packs:
            print(_line(p.poll()))
    else:
        period = float(argv[1]) if len(argv) > 1 and not argv[1].startswith("--") else 2.0
        while True:
            print("\x1b[2J\x1b[H" + "\n".join(_line(p.poll()) for p in packs))
            time.sleep(period)
    return 0


if __name__ == "__main__":
    sys.exit(main())
