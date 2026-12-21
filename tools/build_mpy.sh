#!/bin/sh
# Compile the MicroPython parts of power_hat and pingoblin_battery to .mpy and zip them for a release.
#
#   tools/build_mpy.sh <path-to-mpy-cross>
#
# Output: build/mpy/power_hat/*.mpy, build/mpy/pingoblin_battery/*.mpy,
#   dist/power_hat-mpy-<version>.zip          (both packages: power_hat needs pingoblin_battery)
#   dist/pingoblin_battery-mpy-<version>.zip  (the battery library alone)
# The Linux-only modules are left out (as in the micropython/package.json files):
# power_hat cli.py and pimon.py, pingoblin_battery cli.py.
set -eu
MPY_CROSS=${1:?usage: tools/build_mpy.sh <path-to-mpy-cross>}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"
version() { python3 -c "import re,sys;print(re.search(r'^version = \"([^\"]+)\"', open(sys.argv[1]).read(), re.M).group(1))" "$1"; }
VERSION=$(version pyproject.toml)
BVERSION=$(version battery/pyproject.toml)
rm -rf build/mpy dist && mkdir -p build/mpy/power_hat build/mpy/pingoblin_battery dist
for f in power_hat/*.py; do
  case "$(basename "$f")" in cli.py|pimon.py) continue ;; esac
  "$MPY_CROSS" -o "build/mpy/power_hat/$(basename "$f" .py).mpy" "$f"
done
for f in battery/pingoblin_battery/*.py; do
  case "$(basename "$f")" in cli.py) continue ;; esac
  "$MPY_CROSS" -o "build/mpy/pingoblin_battery/$(basename "$f" .py).mpy" "$f"
done
MPY_INFO=$("$MPY_CROSS" --version)
cat > build/mpy/README.txt <<EOT
power_hat $VERSION and pingoblin_battery $BVERSION, precompiled for MicroPython.

Built with: $MPY_INFO
These files load on MicroPython firmware that uses the same .mpy version
(shown above). Copy the folders to the board:

    mpremote cp -r power_hat :
    mpremote cp -r pingoblin_battery :

power_hat needs pingoblin_battery. For a battery pack on its own, copy only
pingoblin_battery.

Documentation: https://pingoblin.github.io/Battery_Power_HAT/
EOT
cp LICENSE build/mpy/LICENSE
(cd build/mpy && python3 -m zipfile -c "$ROOT/dist/power_hat-mpy-$VERSION.zip" power_hat pingoblin_battery README.txt LICENSE)
(cd build/mpy && python3 -m zipfile -c "$ROOT/dist/pingoblin_battery-mpy-$BVERSION.zip" pingoblin_battery README.txt LICENSE)
ls -l build/mpy/power_hat build/mpy/pingoblin_battery dist
