"""Check that the versions and the MicroPython file lists agree everywhere.

    python3 tools/check_packaging.py [tag]

power_hat: pyproject.toml, power_hat.__version__ and micropython/package.json share one
version (and match the Git tag, e.g. v2.1.0, if one is given).

pingoblin_battery: battery/pyproject.toml, pingoblin_battery.__version__ and
battery/micropython/package.json share one version.

File lists: battery/micropython/package.json lists every pingoblin_battery module except the
Linux-only cli.py; micropython/package.json lists those plus every power_hat module except the
Raspberry Pi-only cli.py and pimon.py, so one `mip install` gets both packages from one tag.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "github:PinGoblin/Battery_Power_HAT/"
PI_ONLY = {"cli.py", "pimon.py"}
BATTERY_LINUX_ONLY = {"cli.py"}


def _read(*parts):
    with open(os.path.join(ROOT, *parts)) as f:
        return f.read()


def _modules(folder, leave_out):
    return {f for f in os.listdir(os.path.join(ROOT, folder)) if f.endswith(".py")} - leave_out


def _check_urls(errors, name, pkg, expected):
    listed = {dest for dest, _ in pkg["urls"]}
    if listed != expected:
        errors.append("%s lists %s, expected %s" % (name, sorted(listed), sorted(expected)))
    for dest, src in pkg["urls"]:
        if not src.startswith(REPO) or not src.endswith("/" + dest):
            errors.append("%s: %s does not match %s" % (name, dest, src))
        elif not os.path.exists(os.path.join(ROOT, src[len(REPO):])):
            errors.append("%s: %s does not exist" % (name, src[len(REPO):]))


def main():
    errors = []
    version = re.compile(r'^version = "([^"]+)"', re.M)
    init = re.compile(r'^__version__ = "([^"]+)"', re.M)

    py = version.search(_read("pyproject.toml")).group(1)
    pkg = json.loads(_read("micropython", "package.json"))
    versions = {"pyproject.toml": py,
                "power_hat/__init__.py": init.search(_read("power_hat", "__init__.py")).group(1),
                "micropython/package.json": pkg["version"]}
    if len(sys.argv) > 1:
        versions["git tag"] = sys.argv[1].lstrip("v")
    if len(set(versions.values())) != 1:
        errors.append("power_hat versions differ: " + ", ".join("%s %s" % kv for kv in versions.items()))

    bpy = version.search(_read("battery", "pyproject.toml")).group(1)
    bpkg = json.loads(_read("battery", "micropython", "package.json"))
    bversions = {"battery/pyproject.toml": bpy,
                 "pingoblin_battery/__init__.py": init.search(
                     _read("battery", "pingoblin_battery", "__init__.py")).group(1),
                 "battery/micropython/package.json": bpkg["version"]}
    if len(set(bversions.values())) != 1:
        errors.append("pingoblin_battery versions differ: " + ", ".join("%s %s" % kv for kv in bversions.items()))

    battery = {"pingoblin_battery/" + f for f in _modules("battery/pingoblin_battery", BATTERY_LINUX_ONLY)}
    hat = {"power_hat/" + f for f in _modules("power_hat", PI_ONLY)}
    _check_urls(errors, "battery/micropython/package.json", bpkg, battery)
    _check_urls(errors, "micropython/package.json", pkg, battery | hat)

    for e in errors:
        print(e)
    if not errors:
        print("packaging OK: power_hat", py, "pingoblin_battery", bpy)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
