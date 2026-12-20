"""pingoblin_battery.ina226: ID check, configuration, calibration and readings."""

import unittest

import bt_helpers  # noqa: F401
from bt_sim import FakeBus, FakeINA226, FakeOther
from pingoblin_battery.bus import BusError, DeviceNotFound
from pingoblin_battery.ina226 import AVERAGING, CONVERSION_US, INA226


def word(ina, reg):
    return ina.r[reg]


class IdentityTests(unittest.TestCase):
    def test_finds_the_chip(self):
        bus = FakeBus()
        ina = INA226(bus, 0x41)
        self.assertEqual(ina.address, 0x41)

    def test_no_chip(self):
        with self.assertRaises(DeviceNotFound) as cm:
            INA226(FakeBus({}), 0x41)
        self.assertIn("0x41", str(cm.exception))

    def test_other_chip_at_the_address(self):
        with self.assertRaises(DeviceNotFound) as cm:
            INA226(FakeBus({0x44: FakeOther()}), 0x44)
        self.assertIn("not an INA226", str(cm.exception))

    def test_die_revision_bits_ignored(self):
        bus = FakeBus()
        bus.ina.r[0xFF] = 0x2261
        INA226(bus, 0x41)

    def test_configure_false_writes_nothing(self):
        bus = FakeBus()
        INA226(bus, 0x41, configure=False)
        self.assertEqual(bus.ina.writes, [])


class ConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.bus = FakeBus()
        self.chip = self.bus.ina

    def test_default_configuration(self):
        INA226(self.bus)
        # 64 samples (code 3), 1.1 ms both channels (code 4), shunt and bus continuous (7)
        self.assertEqual(word(self.chip, 0x00), (3 << 9) | (4 << 6) | (4 << 3) | 7)
        self.assertEqual(word(self.chip, 0x05), 2048)

    def test_every_allowed_setting(self):
        ina = INA226(self.bus)
        for avg in AVERAGING:
            for ct in CONVERSION_US:
                ina.configure(avg, ct)
                cfg = word(self.chip, 0x00)
                self.assertEqual(cfg >> 9 & 7, AVERAGING.index(avg))
                self.assertEqual(cfg >> 6 & 7, CONVERSION_US.index(ct))
                self.assertEqual(cfg >> 3 & 7, CONVERSION_US.index(ct))
                self.assertEqual(cfg & 7, 7)
        self.assertEqual((ina.averaging, ina.conversion_us), (1024, 8244))

    def test_configure_keeps_values_given_none(self):
        ina = INA226(self.bus, averaging=16, conversion_us=588)
        ina.configure()
        self.assertEqual((ina.averaging, ina.conversion_us), (16, 588))

    def test_rejects_bad_values(self):
        ina = INA226(self.bus)
        with self.assertRaises(ValueError):
            ina.configure(averaging=10)
        with self.assertRaises(ValueError):
            ina.configure(conversion_us=1000)
        with self.assertRaises(ValueError):
            INA226(FakeBus(), averaging=3)

    def test_update_time(self):
        self.assertAlmostEqual(INA226(self.bus).update_time_s, 64 * 2 * 1100e-6)

    def test_calibration_limits(self):
        ina = INA226(self.bus)
        self.assertEqual(ina.calibration_value(), 2048)
        ina.shunt_ohm = 0.010
        self.assertEqual(ina.calibration_value(), 1024)
        ina.shunt_ohm = 1e-6
        self.assertEqual(ina.calibration_value(), 0x7FFF)
        ina.shunt_ohm = 100.0
        self.assertEqual(ina.calibration_value(), 1)

    def test_reset(self):
        ina = INA226(self.bus)
        ina.reset()
        self.assertEqual(word(self.chip, 0x00), 0x4127)
        self.assertEqual(word(self.chip, 0x05), 0)


class ReadingTests(unittest.TestCase):
    def setUp(self):
        self.bus = FakeBus()
        self.chip = self.bus.ina
        self.ina = INA226(self.bus)

    def test_discharge(self):
        self.chip.set_pack(7.4, -2.0)               # 2 A out of the pack: IN+ to IN-
        self.assertAlmostEqual(self.ina.shunt_voltage(), 0.010, places=6)
        self.assertAlmostEqual(self.ina.current(), 2.0, places=3)
        self.assertAlmostEqual(self.ina.bus_voltage(), 7.39, places=3)
        v, vsh = self.ina.read()
        self.assertAlmostEqual(v + vsh, 7.4, places=3)

    def test_charge_reads_negative(self):
        self.chip.set_pack(8.1, 1.5)
        self.assertAlmostEqual(self.ina.current(), -1.5, places=3)

    def test_power_register(self):
        self.chip.set_pack(7.5, -2.0)
        self.assertAlmostEqual(self.ina.power(), 7.49 * 2.0, delta=0.05)

    def test_bus_error(self):
        self.chip.fail = True
        with self.assertRaises(BusError):
            self.ina.bus_voltage()

    def test_full_scale(self):
        self.chip.set_pack(8.0, -20.0)              # beyond 81.92 mV: the register saturates
        self.assertAlmostEqual(self.ina.current(), 32767 * 2.5e-6 / 0.005, places=3)


class SimulatorTests(unittest.TestCase):
    def test_fake_defaults(self):
        chip = FakeINA226()
        self.assertEqual(chip.read(0xFE, 4), b"\x54\x49\x22\x60")


if __name__ == "__main__":
    unittest.main()
