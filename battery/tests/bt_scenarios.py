"""End-to-end scenarios for pingoblin_battery against the INA226 simulator.

Runs on CPython and MicroPython without any test framework, from the battery/ folder:

    python3 tests/bt_scenarios.py
    micropython tests/bt_scenarios.py

The unittest suite runs the same scenarios through tests/test_bt_scenarios.py.
"""

import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tests")

from pingoblin_battery import pack as pack_mod
from pingoblin_battery import Pack, find_packs, INA226
from bt_sim import FakeBus, FakeINA226, FakeOther


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


CLOCK = Clock()
TESTS = []


def test(fn):
    TESTS.append(fn)
    return fn


def run_for(pack, seconds, step=2.0):
    s = None
    end = CLOCK.t + seconds
    while CLOCK.t < end:
        CLOCK.t += step
        s = pack.poll()
    return s


@test
def finds_packs_and_skips_other_chips():
    bus = FakeBus({0x41: FakeINA226(), 0x44: FakeOther(), 0x45: FakeINA226()})
    assert find_packs(bus) == [0x41, 0x45], find_packs(bus)


@test
def configures_the_monitor():
    bus = FakeBus()
    INA226(bus)
    assert bus.ina.r[0x00] == (3 << 9) | (4 << 6) | (4 << 3) | 7
    assert bus.ina.r[0x05] == 2048


@test
def discharge_counts_down():
    bus = FakeBus()
    pack = Pack(bus, pack="quad")
    bus.ina.set_pack(7.6, -2.0)
    s0 = run_for(pack, 2)
    assert s0.ok and s0.discharging and abs(s0.current + 2.0) < 0.001
    s1 = run_for(pack, 1800)
    assert abs((s0.remaining_mah - s1.remaining_mah) - 1000) < 5, s1.remaining_mah
    assert s1.time_to_empty_h is not None


@test
def full_at_taper():
    bus = FakeBus()
    pack = Pack(bus)
    bus.ina.set_pack(7.4, -1.0)
    run_for(pack, 10)
    bus.ina.set_pack(8.19, 0.05)
    s = run_for(pack, 4)
    assert s.soc == 100.0, s.soc


@test
def lost_monitor_is_reported_then_recovers():
    bus = FakeBus()
    pack = Pack(bus)
    bus.ina.fail = True
    s = run_for(pack, 2)
    assert not s.ok and s.voltage is None
    bus.ina.fail = False
    assert run_for(pack, 2).ok


@test
def low_battery_asks_for_shutdown():
    bus = FakeBus()
    pack = Pack(bus)
    bus.ina.set_pack(6.0, -1.0)
    assert run_for(pack, 4).should_shutdown


def main():
    pack_mod.now_s = CLOCK
    failed = 0
    for t in TESTS:
        CLOCK.t = 1000.0
        try:
            t()
            print("PASS", t.__name__)
        except Exception as e:
            failed += 1
            print("FAIL", t.__name__, repr(e))
            if sys.implementation.name != "micropython":
                import traceback
                traceback.print_exc()
    print("{} tests, {} failed".format(len(TESTS), failed))
    return failed


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
