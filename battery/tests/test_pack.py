"""pingoblin_battery.pack: finding packs, readings, state of charge and persistence."""

import json
import os
import shutil
import tempfile
import unittest

import bt_helpers
from bt_sim import FakeBus, FakeINA226, FakeOther
from pingoblin_battery import pack as pack_mod
from pingoblin_battery.bus import DeviceNotFound
from pingoblin_battery.pack import ADDRESSES, Pack, PackStatus, find_packs
from pingoblin_battery.packs import QUAD


class PackTestCase(unittest.TestCase):
    def setUp(self):
        self.clock = bt_helpers.FakeClock()
        self._real_now = pack_mod.now_s
        pack_mod.now_s = self.clock
        self.tmp = tempfile.mkdtemp(prefix="pingoblin_battery_test_")

    def tearDown(self):
        pack_mod.now_s = self._real_now
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_for(self, pack, seconds, step=2.0):
        s = None
        end = self.clock.t + seconds
        while self.clock.t < end:
            self.clock.advance(step)
            s = pack.poll()
        return s


class FindTests(unittest.TestCase):
    def test_finds_every_address(self):
        bus = FakeBus({a: FakeINA226() for a in ADDRESSES})
        self.assertEqual(find_packs(bus), [0x41, 0x40, 0x45, 0x44])

    def test_skips_other_chips(self):
        bus = FakeBus({0x44: FakeOther(), 0x45: FakeINA226()})
        self.assertEqual(find_packs(bus), [0x45])

    def test_none(self):
        self.assertEqual(find_packs(FakeBus({})), [])


class ConstructionTests(PackTestCase):
    def test_required_raises_with_hint(self):
        bus = FakeBus({0x45: FakeINA226()})
        with self.assertRaises(DeviceNotFound) as cm:
            Pack(bus, 0x41)
        self.assertIn("0x45", str(cm.exception))         # tells the user where a pack is

    def test_not_required_reports_until_connected(self):
        bus = FakeBus({})
        pack = Pack(bus, 0x41, required=False)
        s = pack.poll()
        self.assertFalse(s.ok)
        self.assertIsNone(s.voltage)
        self.assertIn("no answer", repr(s))
        bus.devices[0x41] = FakeINA226()
        s = pack.poll()
        self.assertTrue(s.ok)

    def test_quad_spec(self):
        pack = Pack(FakeBus(), pack="quad", cell_capacity_mah=2500)
        self.assertIs(pack.spec, QUAD)
        self.assertAlmostEqual(pack.battery.cell_capacity_mah * pack.battery.parallel, 5000)

    def test_unknown_pack(self):
        with self.assertRaises(ValueError):
            Pack(FakeBus(), pack="triple")

    def test_read_without_monitor(self):
        bus = FakeBus({})
        pack = Pack(bus, required=False)
        with self.assertRaises(DeviceNotFound):
            pack.read()


class ReadingTests(PackTestCase):
    def setUp(self):
        super().setUp()
        self.bus = FakeBus()
        self.pack = Pack(self.bus)

    def test_read_sign_and_voltage(self):
        self.bus.ina.set_pack(7.40, -2.0)
        v, i = self.pack.read()
        self.assertAlmostEqual(v, 7.40, places=3)
        self.assertAlmostEqual(i, -2.0, places=3)

    def test_poll_discharging(self):
        self.bus.ina.set_pack(7.40, -1.5)
        self.clock.advance(2)
        s = self.pack.poll()
        self.assertTrue(s.ok and s.discharging and not s.charging)
        self.assertAlmostEqual(s.cell_voltage, 3.70, places=3)
        self.assertAlmostEqual(s.power, 7.40 * 1.5, places=2)       # positive: the pack supplies power
        self.assertIsNotNone(s.soc)
        self.assertIsNotNone(s.time_to_empty_h)
        self.assertIsNone(s.time_to_full_h)
        self.assertIn("0x41", repr(s))
        json.dumps(s.to_dict())

    def test_poll_charging(self):
        self.bus.ina.set_pack(7.80, 1.2)
        self.clock.advance(2)
        s = self.pack.poll()
        self.assertTrue(s.charging)
        self.assertLess(s.power, 0)
        self.assertIsNotNone(s.time_to_full_h)

    def test_coulomb_count(self):
        self.bus.ina.set_pack(7.60, -1.0)
        s0 = self.run_for(self.pack, 2)
        s1 = self.run_for(self.pack, 3600)
        self.assertAlmostEqual(s0.remaining_mah - s1.remaining_mah, 1000, delta=5)

    def test_bus_failure_then_recovery(self):
        self.bus.ina.set_pack(7.60, -1.0)
        self.run_for(self.pack, 10)
        self.bus.ina.fail = True
        s = self.run_for(self.pack, 2)
        self.assertFalse(s.ok)
        self.assertIsNone(self.pack.ina)
        self.bus.ina.fail = False
        s = self.run_for(self.pack, 2)
        self.assertTrue(s.ok)

    def test_full_at_taper(self):
        self.bus.ina.set_pack(7.40, -1.0)
        self.run_for(self.pack, 10)
        self.assertLess(self.pack.battery.soc, 90)
        self.bus.ina.set_pack(8.19, 0.08)                 # taper below C/20 at the charge voltage
        s = self.run_for(self.pack, 4)
        self.assertEqual(s.soc, 100.0)
        self.assertTrue(self.pack.battery.anchored)

    def test_not_full_while_charging_hard(self):
        self.bus.ina.set_pack(8.19, 1.0)
        s = self.run_for(self.pack, 4)
        self.assertLess(s.soc, 100.0)


class ShutdownTests(PackTestCase):
    def test_low_voltage_while_discharging(self):
        bus = FakeBus()
        pack = Pack(bus)
        bus.ina.set_pack(6.1, -1.0)
        s = self.run_for(pack, 4)
        self.assertTrue(s.should_shutdown)
        self.assertTrue(s.low)

    def test_not_while_charging(self):
        bus = FakeBus()
        pack = Pack(bus)
        bus.ina.set_pack(6.1, 0.5)
        self.assertFalse(self.run_for(pack, 4).should_shutdown)

    def test_low_soc_limit(self):
        bus = FakeBus()
        pack = Pack(bus, low_battery_soc=50, low_battery_voltage=5.0)
        bus.ina.set_pack(7.3, -1.0)                       # about 40 % from the voltage
        self.assertTrue(self.run_for(pack, 4).should_shutdown)


class StateTests(PackTestCase):
    def test_saves_and_restores_learning_not_soc(self):
        path = os.path.join(self.tmp, "pack.json")
        bus = FakeBus()
        pack = Pack(bus, state_file=path)
        pack.battery.learned_capacity_mah = 2600.0
        pack.battery.cycle_mah = 1234.0
        pack.battery.soc = 12.0
        pack.save_state()
        with open(path) as f:
            self.assertEqual(json.load(f)["battery"]["learned_capacity_mah"], 2600.0)
        again = Pack(bus, state_file=path)
        self.assertEqual(again.battery.learned_capacity_mah, 2600.0)
        self.assertEqual(again.battery.cycle_mah, 1234.0)
        self.assertIsNone(again.battery.soc)              # started from the voltage instead

    def test_poll_saves_every_five_minutes(self):
        path = os.path.join(self.tmp, "pack.json")
        bus = FakeBus()
        pack = Pack(bus, state_file=path)
        self.clock.advance(2)
        pack.poll()
        self.assertTrue(os.path.exists(path))
        os.remove(path)
        self.run_for(pack, 60)
        self.assertFalse(os.path.exists(path))
        self.run_for(pack, 300)
        self.assertTrue(os.path.exists(path))

    def test_bad_or_missing_file_ignored(self):
        path = os.path.join(self.tmp, "pack.json")
        with open(path, "w") as f:
            f.write("not json")
        Pack(FakeBus(), state_file=path)
        Pack(FakeBus(), state_file=os.path.join(self.tmp, "missing.json"))
        pack = Pack(FakeBus(), state_file=os.path.join(self.tmp, "no", "such", "dir.json"))
        pack.save_state()                                 # unwritable: kept in memory

    def test_new_cells_fitted(self):
        bus = FakeBus()
        pack = Pack(bus, state_file=os.path.join(self.tmp, "pack.json"))
        pack.battery.learned_capacity_mah = 2000.0
        pack.battery.soc = 50.0
        pack.new_cells_fitted()
        self.assertIsNone(pack.battery.learned_capacity_mah)
        self.assertIsNone(pack.battery.soc)
        bus.ina.set_pack(7.6, -0.5)
        self.clock.advance(2)
        self.assertIsNotNone(pack.poll().soc)

    def test_no_state_file(self):
        pack = Pack(FakeBus())
        pack.save_state()
        self.assertIsNotNone(pack._last_save)


class StatusTests(unittest.TestCase):
    def test_empty_status(self):
        s = PackStatus(1.0, 0x40)
        self.assertFalse(s.ok)
        self.assertEqual(s.to_dict()["address"], 0x40)


if __name__ == "__main__":
    unittest.main()
