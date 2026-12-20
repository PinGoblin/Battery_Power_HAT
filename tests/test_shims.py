"""power_hat keeps its old module names: power_hat.bus, power_hat.battery and power_hat._compat
re-export the battery library's objects, so existing code and `except` clauses keep working."""

import unittest

import helpers  # noqa: F401
import pingoblin_battery
from pingoblin_battery import _compat as bt_compat, bus as bt_bus, monitor as bt_monitor
import power_hat
from power_hat import _compat, battery, bus


class ShimTests(unittest.TestCase):
    def test_bus_names_are_the_same_objects(self):
        for name in ("PowerError", "DeviceNotFound", "BusError", "NotSupported", "LinuxI2C", "I2CDevice", "open_bus"):
            with self.subTest(name=name):
                self.assertIs(getattr(bus, name), getattr(bt_bus, name))
                self.assertIs(getattr(power_hat, name), getattr(bt_bus, name))

    def test_battery_names_are_the_same_objects(self):
        for name in ("OCV_TABLE", "soc_from_ocv", "BatteryMonitor"):
            with self.subTest(name=name):
                self.assertIs(getattr(battery, name), getattr(bt_monitor, name))
        self.assertIs(power_hat.BatteryMonitor, pingoblin_battery.BatteryMonitor)

    def test_compat_names_are_the_same_objects(self):
        for name in ("MICROPYTHON", "const", "ticks_ms", "ticks_diff", "sleep_ms", "now_s", "wall_time",
                     "to_signed16", "clamp"):
            with self.subTest(name=name):
                self.assertIs(getattr(_compat, name), getattr(bt_compat, name))

    def test_one_except_catches_both_libraries(self):
        with self.assertRaises(power_hat.PowerError):
            raise pingoblin_battery.DeviceNotFound("pack")


if __name__ == "__main__":
    unittest.main()
