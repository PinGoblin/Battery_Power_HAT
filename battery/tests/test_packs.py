"""pingoblin_battery.packs: the DUAL and QUAD ratings."""

import unittest

import bt_helpers  # noqa: F401
from pingoblin_battery.packs import DUAL, PACKS, QUAD, PackSpec, pack_spec


class SpecTests(unittest.TestCase):
    def test_dual(self):
        self.assertEqual((DUAL.series, DUAL.parallel, DUAL.cells), (2, 1, 2))
        self.assertEqual(DUAL.max_charge_current, 2.0)
        self.assertIn("DUAL", DUAL.name)
        self.assertEqual(repr(DUAL), "PackSpec(PinGoblin Battery Pack DUAL, 2S1P)")

    def test_quad(self):
        self.assertEqual((QUAD.series, QUAD.parallel, QUAD.cells), (2, 2, 4))
        self.assertEqual(QUAD.max_charge_current, 4.0)

    def test_shared_ratings(self):
        for spec in (DUAL, QUAD):
            with self.subTest(spec=spec.name):
                self.assertEqual(spec.continuous_current, 5.0)
                lo, hi = spec.voltage_range
                self.assertAlmostEqual(lo, 5.6)
                self.assertAlmostEqual(hi, 8.5)
                self.assertEqual(spec.balance_voltage, 4.20)
                self.assertEqual(spec.temperature_cutoff, 60.4)

    def test_names_never_say_ups(self):
        for spec in PACKS.values():
            self.assertTrue(spec.name.startswith("PinGoblin Battery Pack "))
            self.assertNotIn("UPS", spec.name)

    def test_lookup(self):
        self.assertIs(pack_spec("dual"), DUAL)
        self.assertIs(pack_spec("QUAD"), QUAD)
        self.assertIs(pack_spec(QUAD), QUAD)
        custom = PackSpec("Test", 3, 1, 1.0)
        self.assertIs(pack_spec(custom), custom)
        with self.assertRaises(ValueError):
            pack_spec("triple")


if __name__ == "__main__":
    unittest.main()
