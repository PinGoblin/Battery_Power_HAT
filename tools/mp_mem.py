"""Measure the RAM power_hat uses under MicroPython (run with the unix port).

    micropython tools/mp_mem.py <dir>

<dir> is the folder that holds the power_hat package: "." for the .py source (with
pingoblin_battery in battery/), or "build/mpy" for the compiled .mpy files of both. Prints the bytes still allocated after
the import, and after creating a Power object on the register simulator and polling it.
Exits with an error (MemoryError) if the heap is too small.
"""
import gc
import sys

sys.path.insert(0, "tests")
from sim import FakeI2C   # loaded before the baseline so it is not counted

_dir = sys.argv[1] if len(sys.argv) > 1 else "."
sys.path.insert(0, _dir)
if _dir == ".":
    sys.path.insert(0, "battery")   # pingoblin_battery source; build/mpy holds both packages
gc.collect()
base = gc.mem_alloc()

import power_hat            # noqa: E402

gc.collect()
imported = gc.mem_alloc() - base

bus = FakeI2C()
bus.bq.set_status()
bus.stusb.set_attached()
bus.stusb.set_contract(2, 3.0)
hat = power_hat.Power(bus, pi_monitor=False)
hat.poll()
hat.poll()
gc.collect()
running = gc.mem_alloc() - base
print("import_bytes", imported)
print("running_bytes", running)
